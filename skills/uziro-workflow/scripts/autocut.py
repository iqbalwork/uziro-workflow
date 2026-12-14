#!/usr/bin/env python3
"""Transcript + RMS silence auto rough-cut tool for @uziro.id talking-head videos."""
from __future__ import annotations

import argparse
import difflib
import json
import re
import subprocess
import sys
import tempfile
import wave
from pathlib import Path
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent

FILLER_TOKENS = {
    "e",
    "ee",
    "eee",
    "eeee",
    "eh",
    "ehh",
    "em",
    "emm",
    "emmm",
    "hmm",
    "hm",
    "hmmm",
    "uh",
    "uhh",
    "um",
    "umm",
    "ah",
    "ahh",
    "anu",
    "ya",
    "apa",
    "oke",
}
FILLER_PHRASES = {
    "apa ya",
    "gimana ya",
    "nah itu",
    "bentar",
    "tunggu",
}


def resolve_transcribe_script(override: Path | None = None) -> Path | None:
    if override is not None:
        resolved = override.resolve()
        return resolved if resolved.is_file() else None
    candidates = [
        SCRIPT_DIR / "transcribe.py",
        Path.cwd() / "scripts" / "transcribe.py",
    ]
    for path in candidates:
        if path.is_file():
            return path
    return None


def run_cmd(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, check=True, text=True, capture_output=True)


def get_ffmpeg_major_version() -> int:
    try:
        res = run_cmd(["ffmpeg", "-version"])
        first_line = res.stdout.splitlines()[0] if res.stdout else ""
        match = re.search(r"ffmpeg version [a-zA-Z]?(\d+)", first_line)
        if match:
            return int(match.group(1))
    except Exception:
        pass
    return 6


def probe_media(media_path: Path) -> tuple[float, bool]:
    res = run_cmd(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "stream=codec_type:format=duration",
            "-of",
            "json",
            str(media_path),
        ]
    )
    info = json.loads(res.stdout)
    streams = info.get("streams", [])
    has_video = any(s.get("codec_type") == "video" for s in streams)
    duration = float(info.get("format", {}).get("duration", 0.0) or 0.0)
    return duration, has_video


def extract_wav(media_path: Path, wav_path: Path, sample_rate: int = 16000, channels: int = 1) -> None:
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-i",
            str(media_path),
            "-vn",
            "-ac",
            str(channels),
            "-ar",
            str(sample_rate),
            "-c:a",
            "pcm_s16le",
            str(wav_path),
        ],
        check=True,
    )


def load_wav_mono(wav_path: Path) -> tuple[np.ndarray, int]:
    with wave.open(str(wav_path), "rb") as wf:
        sr = wf.getframerate()
        n_channels = wf.getnchannels()
        sampwidth = wf.getsampwidth()
        raw = wf.readframes(wf.getnframes())

    if sampwidth != 2:
        raise ValueError(f"Expected 16-bit PCM WAV, got {sampwidth * 8}-bit")

    samples = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if n_channels > 1:
        samples = samples.reshape(-1, n_channels).mean(axis=1)
    return samples, sr


def compute_speech_mask(samples: np.ndarray, sr: int, silence_db: float) -> tuple[np.ndarray, float]:
    hop_sec = 0.010
    hop = max(1, int(round(hop_sec * sr)))
    n_frames = len(samples) // hop
    if n_frames == 0:
        return np.zeros(1, dtype=bool), hop_sec

    frames = samples[: n_frames * hop].reshape(n_frames, hop)
    rms = np.sqrt(np.mean(frames ** 2, axis=1) + 1e-12)
    db = 20.0 * np.log10(rms)
    is_speech = db > silence_db

    # 50 ms dilation to avoid chopping soft consonants
    pad_f = 5
    dilated = np.copy(is_speech)
    for k in range(1, pad_f + 1):
        dilated[:-k] |= is_speech[k:]
        dilated[k:] |= is_speech[:-k]
    return dilated, hop_sec


def normalize_words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def is_filler_text(text: str) -> bool:
    tokens = normalize_words(text)
    if not tokens:
        return True
    joined = " ".join(tokens)
    if joined in FILLER_PHRASES:
        return True
    if len(tokens) <= 2 and all(tok in FILLER_TOKENS for tok in tokens):
        return True
    return False


def split_and_tighten_segments(
    raw_segments: list[dict[str, Any]],
    captions: list[dict[str, Any]],
    speech_mask: np.ndarray,
    hop_sec: float,
    duration_sec: float,
    min_silence: float,
    keep_pause: float,
    pad_sec: float,
) -> list[dict[str, Any]]:
    n_frames = len(speech_mask)
    min_sil_frames = max(1, int(round(min_silence / hop_sec)))
    half_pause_sec = keep_pause / 2.0

    refined: list[dict[str, Any]] = []
    seg_counter = 1

    for seg in raw_segments:
        s0 = max(0.0, float(seg["startMs"]) / 1000.0)
        s1 = min(duration_sec, float(seg["endMs"]) / 1000.0)
        text = str(seg.get("text", "")).strip()
        if s1 <= s0:
            continue

        f0 = max(0, int(s0 / hop_sec))
        f1 = min(n_frames, max(f0 + 1, int(np.ceil(s1 / hop_sec))))
        local_mask = speech_mask[f0:f1]

        # Find internal silence runs >= min_sil_frames
        sil_runs: list[tuple[int, int]] = []
        i = 0
        while i < len(local_mask):
            if not local_mask[i]:
                j = i
                while j < len(local_mask) and not local_mask[j]:
                    j += 1
                if (j - i) >= min_sil_frames and i > 0 and j < len(local_mask):
                    sil_runs.append((f0 + i, f0 + j))
                i = j
            else:
                i += 1

        sub_ranges: list[tuple[float, float]] = []
        cur_start_f = f0
        for sil_a, sil_b in sil_runs:
            sub_end = min(duration_sec, sil_a * hop_sec + half_pause_sec)
            sub_start = max(0.0, cur_start_f * hop_sec)
            if sub_end > sub_start + 0.08:
                sub_ranges.append((sub_start, sub_end))
            cur_start_f = max(0, sil_b - int(round(half_pause_sec / hop_sec)))
        tail_start = max(0.0, cur_start_f * hop_sec)
        if s1 > tail_start + 0.08:
            sub_ranges.append((tail_start, s1))
        if not sub_ranges:
            sub_ranges = [(s0, s1)]

        seg_words = [
            w
            for w in captions
            if (w.get("timestampMs", (w["startMs"] + w["endMs"]) / 2) / 1000.0) >= s0 - 0.05
            and (w.get("timestampMs", (w["startMs"] + w["endMs"]) / 2) / 1000.0) <= s1 + 0.05
        ]

        for a, b in sub_ranges:
            fa = max(0, int(a / hop_sec))
            fb = min(n_frames, max(fa + 1, int(np.ceil(b / hop_sec))))
            active = np.flatnonzero(speech_mask[fa:fb])
            if len(active) > 0:
                ta = max(0.0, (fa + int(active[0])) * hop_sec - pad_sec)
                tb = min(duration_sec, (fa + int(active[-1]) + 1) * hop_sec + pad_sec)
            else:
                ta, tb = a, b

            if tb <= ta + 0.05:
                continue

            if len(sub_ranges) == 1 or not seg_words:
                sub_text = text
            else:
                matched_words = [
                    str(w["text"])
                    for w in seg_words
                    if a - 0.05 <= (w.get("timestampMs", (w["startMs"] + w["endMs"]) / 2) / 1000.0) <= b + 0.05
                ]
                sub_text = "".join(matched_words).strip() or text

            refined.append(
                {
                    "id": f"seg-{seg_counter:03d}",
                    "startSec": round(ta, 3),
                    "endSec": round(tb, 3),
                    "text": sub_text,
                    "keep": True,
                    "reason": "speech",
                }
            )
            seg_counter += 1

    return refined


def flag_fillers_and_retakes(segments: list[dict[str, Any]], retake_threshold: float) -> None:
    for seg in segments:
        if is_filler_text(seg["text"]):
            seg["keep"] = False
            seg["reason"] = "filler"

    for i, seg in enumerate(segments):
        if not seg["keep"]:
            continue
        toks_i = normalize_words(seg["text"])
        if len(toks_i) < 2:
            continue
        norm_i = " ".join(toks_i)

        checked = 0
        for j in range(i + 1, len(segments)):
            nxt = segments[j]
            if not nxt["keep"]:
                continue
            checked += 1
            toks_j = normalize_words(nxt["text"])
            if not toks_j:
                continue
            norm_j = " ".join(toks_j)

            ratio = difflib.SequenceMatcher(None, norm_i, norm_j).ratio()
            prefix_match = (
                len(toks_i) <= len(toks_j)
                and len(toks_i) >= 2
                and toks_j[: len(toks_i)] == toks_i
            )
            opening_match = (
                len(toks_i) >= 3
                and len(toks_j) >= 3
                and toks_i[:3] == toks_j[:3]
                and len(toks_j) >= len(toks_i)
            )

            if (prefix_match or opening_match or ratio >= retake_threshold) and len(toks_j) >= len(toks_i):
                seg["keep"] = False
                seg["reason"] = f"suspected_retake_of_{nxt['id']}"
                break

            if checked >= 2:
                break


def cmd_analyze(args: argparse.Namespace) -> int:
    media_path = args.media.resolve()
    if not media_path.is_file():
        print(f"Error: file media tidak ditemukan: {media_path}", file=sys.stderr)
        return 1

    duration_sec, has_video = probe_media(media_path)
    out_plan = (args.out or (media_path.parent / "roughcut-plan.json")).resolve()
    words_path = (args.words or (media_path.parent / f"{media_path.stem}-words.json")).resolve()

    with tempfile.TemporaryDirectory(prefix="uziro-analyze-") as tmpdir:
        tmp_wav = Path(tmpdir) / "audio16k.wav"
        extract_wav(media_path, tmp_wav, sample_rate=16000, channels=1)

        if not words_path.is_file():
            transcribe_script = resolve_transcribe_script(args.transcribe_script)
            if transcribe_script is None:
                print(
                    "Error: transcribe.py tidak ditemukan (cek folder scripts skill atau --transcribe-script).",
                    file=sys.stderr,
                )
                return 1
            print(f"Menjalankan transcribe offline -> {words_path} ...")
            subprocess.run(
                [sys.executable, str(transcribe_script), str(tmp_wav), str(words_path)],
                check=True,
            )

        words_payload = json.loads(words_path.read_text(encoding="utf-8"))
        samples, sr = load_wav_mono(tmp_wav)

    if duration_sec <= 0.0:
        duration_sec = float(words_payload.get("durationSec", len(samples) / sr))

    speech_mask, hop_sec = compute_speech_mask(samples, sr, args.silence_db)
    raw_segments = words_payload.get("segments", [])
    captions = words_payload.get("captions", [])

    if not raw_segments:
        print("Error: tidak ada segmen speech di file transkrip.", file=sys.stderr)
        return 1

    refined = split_and_tighten_segments(
        raw_segments=raw_segments,
        captions=captions,
        speech_mask=speech_mask,
        hop_sec=hop_sec,
        duration_sec=duration_sec,
        min_silence=args.min_silence,
        keep_pause=args.keep_pause,
        pad_sec=args.pad,
    )
    flag_fillers_and_retakes(refined, retake_threshold=args.retake_threshold)

    plan = {
        "source": str(media_path),
        "wordsFile": str(words_path),
        "hasVideo": has_video,
        "durationSec": round(duration_sec, 3),
        "settings": {
            "silenceDb": args.silence_db,
            "minSilenceSec": args.min_silence,
            "keepPauseSec": args.keep_pause,
            "padSec": args.pad,
            "retakeThreshold": args.retake_threshold,
        },
        "segments": refined,
    }
    out_plan.parent.mkdir(parents=True, exist_ok=True)
    out_plan.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")

    kept_dur = sum(s["endSec"] - s["startSec"] for s in refined if s["keep"])
    print(f"\nRough-cut plan ditulis ke: {out_plan}")
    print(f"Durasi asli: {duration_sec:.2f}s -> Estimasi hasil: {kept_dur:.2f}s (hemat {max(0.0, duration_sec - kept_dur):.2f}s)\n")
    print(f"{'ID':<8} {'ACT':<5} {'RANGE':<15} {'DUR':<6} {'REASON':<26} TEXT")
    print("-" * 96)
    for s in refined:
        act = "KEEP" if s["keep"] else "DROP"
        rng = f"{s['startSec']:.2f}-{s['endSec']:.2f}"
        dur = f"{s['endSec'] - s['startSec']:.2f}s"
        txt = s["text"] if len(s["text"]) <= 44 else s["text"][:41] + "..."
        print(f"{s['id']:<8} {act:<5} {rng:<15} {dur:<6} {s['reason']:<26} {txt}")

    return 0


def merge_kept_intervals(
    segments: list[dict[str, Any]],
    duration_sec: float,
    merge_gap: float = 0.08,
) -> list[tuple[float, float]]:
    intervals = sorted(
        (
            max(0.0, float(s["startSec"])),
            min(duration_sec if duration_sec > 0 else float(s["endSec"]), float(s["endSec"])),
        )
        for s in segments
        if s.get("keep", True) and float(s["endSec"]) > float(s["startSec"])
    )
    if not intervals:
        return []
    merged: list[tuple[float, float]] = [intervals[0]]
    for a, b in intervals[1:]:
        pa, pb = merged[-1]
        if a <= pb + merge_gap:
            merged[-1] = (pa, max(pb, b))
        else:
            merged.append((a, b))
    return merged


def cmd_apply(args: argparse.Namespace) -> int:
    plan_path = args.plan.resolve()
    if not plan_path.is_file():
        print(f"Error: file plan tidak ditemukan: {plan_path}", file=sys.stderr)
        return 1

    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    source_path = Path(plan["source"]).resolve()
    if not source_path.is_file():
        print(f"Error: file sumber tidak ditemukan: {source_path}", file=sys.stderr)
        return 1

    duration_sec, has_video = probe_media(source_path)
    segments = plan.get("segments", [])
    kept = merge_kept_intervals(segments, duration_sec=duration_sec)
    if not kept:
        print("Error: tidak ada segmen dengan keep=true di roughcut-plan.json.", file=sys.stderr)
        return 1

    default_ext = ".mp4" if has_video else ".wav"
    if args.out:
        out_path = args.out.resolve()
    else:
        base_dir = plan_path.parent.parent if plan_path.parent.name == "raw" else plan_path.parent
        out_path = (base_dir / f"aroll{default_ext}").resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    filter_lines: list[str] = []
    concat_inputs: list[str] = []

    for idx, (a, b) in enumerate(kept):
        if has_video:
            filter_lines.append(f"[0:v]trim=start={a:.3f}:end={b:.3f},setpts=PTS-STARTPTS[v{idx}];")
            filter_lines.append(f"[0:a]atrim=start={a:.3f}:end={b:.3f},asetpts=PTS-STARTPTS[a{idx}];")
            concat_inputs.append(f"[v{idx}][a{idx}]")
        else:
            filter_lines.append(f"[0:a]atrim=start={a:.3f}:end={b:.3f},asetpts=PTS-STARTPTS[a{idx}];")
            concat_inputs.append(f"[a{idx}]")

    n_seg = len(kept)
    if has_video:
        filter_lines.append(f"{''.join(concat_inputs)}concat=n={n_seg}:v=1:a=1[vout][acat];")
    else:
        filter_lines.append(f"{''.join(concat_inputs)}concat=n={n_seg}:v=0:a=1[acat];")

    if not args.no_polish:
        filter_lines.append(
            "[acat]highpass=f=80,"
            "acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=2,"
            "loudnorm=I=-16:TP=-1.5:LRA=9[aout]"
        )
    else:
        filter_lines.append("[acat]anull[aout]")

    filter_script_text = "\n".join(filter_lines)

    with tempfile.TemporaryDirectory(prefix="uziro-apply-") as tmpdir:
        cmd = [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-i",
            str(source_path),
        ]
        if len(filter_script_text) < 16000:
            cmd.extend(["-filter_complex", filter_script_text])
        else:
            script_file = Path(tmpdir) / "filter.txt"
            script_file.write_text(filter_script_text, encoding="utf-8")
            flag = "-/filter_complex" if get_ffmpeg_major_version() >= 7 else "-filter_complex_script"
            cmd.extend([flag, str(script_file)])

        if has_video:
            cmd.extend(
                [
                    "-map",
                    "[vout]",
                    "-map",
                    "[aout]",
                    "-c:v",
                    "libx264",
                    "-preset",
                    "medium",
                    "-crf",
                    "18",
                    "-pix_fmt",
                    "yuv420p",
                    "-c:a",
                    "aac",
                    "-ar",
                    "48000",
                    "-ac",
                    "2",
                    "-b:a",
                    "192k",
                    "-movflags",
                    "+faststart",
                ]
            )
        else:
            cmd.extend(["-map", "[aout]", "-ar", "48000", "-ac", "2"])
            if out_path.suffix.lower() == ".wav":
                cmd.extend(["-c:a", "pcm_s16le"])
            else:
                cmd.extend(["-c:a", "aac", "-b:a", "192k"])

        cmd.append(str(out_path))
        subprocess.run(cmd, check=True)

    aroll_wav = out_path.parent / "aroll.wav"
    if out_path != aroll_wav:
        extract_wav(out_path, aroll_wav, sample_rate=48000, channels=2)

    if not args.no_retranscribe:
        transcribe_script = resolve_transcribe_script(args.transcribe_script)
        if transcribe_script is None:
            print("Warning: transcribe.py tidak ditemukan, lewati re-transcribe.", file=sys.stderr)
        else:
            words_out = out_path.parent / "words.json"
            subprocess.run(
                [sys.executable, str(transcribe_script), str(aroll_wav), str(words_out)],
                check=True,
            )

    new_dur, _ = probe_media(out_path)
    print(f"Rough-cut selesai ({n_seg} segmen): {duration_sec:.2f}s -> {new_dur:.2f}s")
    print(f"  - Output : {out_path}")
    print(f"  - Audio  : {aroll_wav}")
    if not args.no_retranscribe and (out_path.parent / "words.json").is_file():
        print(f"  - Words  : {out_path.parent / 'words.json'}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Auto rough-cut talking-head berbasis transcript & RMS silence."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_an = sub.add_parser("analyze", help="Analisis media + transkrip -> roughcut-plan.json")
    p_an.add_argument("media", type=Path, help="Path ke raw.mp4 atau audio")
    p_an.add_argument("--words", type=Path, default=None, help="Path words.json opsional")
    p_an.add_argument("--out", type=Path, default=None, help="Path output roughcut-plan.json")
    p_an.add_argument("--silence-db", type=float, default=-38.0, help="Threshold hening dBFS")
    p_an.add_argument("--min-silence", type=float, default=0.40, help="Jeda minimum untuk dipotong (detik)")
    p_an.add_argument("--keep-pause", type=float, default=0.14, help="Sisa jeda alami antar potong (detik)")
    p_an.add_argument("--pad", type=float, default=0.06, help="Padding aman ujung speech (detik)")
    p_an.add_argument("--retake-threshold", type=float, default=0.55, help="Ambang similarity deteksi retake")
    p_an.add_argument("--transcribe-script", type=Path, default=None, help="Override path ke transcribe.py")

    p_ap = sub.add_parser("apply", help="Potong media sesuai roughcut-plan.json")
    p_ap.add_argument("plan", type=Path, help="Path ke roughcut-plan.json")
    p_ap.add_argument("--out", type=Path, default=None, help="Path output aroll.mp4")
    p_ap.add_argument("--no-polish", action="store_true", help="Lewati highpass/compressor/loudnorm -16 LUFS")
    p_ap.add_argument("--no-retranscribe", action="store_true", help="Lewati re-transcribe ke words.json")
    p_ap.add_argument("--transcribe-script", type=Path, default=None, help="Override path ke transcribe.py")

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    if args.command == "analyze":
        return cmd_analyze(args)
    if args.command == "apply":
        return cmd_apply(args)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
