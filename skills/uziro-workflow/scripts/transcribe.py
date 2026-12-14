#!/usr/bin/env python3
"""Offline word-level transcription CLI powered by faster-whisper."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from faster_whisper import WhisperModel


def transcribe(
    audio_path: Path,
    out_path: Path,
    language: str = "id",
    model_size: str = "small",
    device: str = "cpu",
    compute_type: str = "int8",
) -> None:
    model = WhisperModel(model_size, device=device, compute_type=compute_type)
    segments, info = model.transcribe(
        str(audio_path),
        language=language,
        word_timestamps=True,
        vad_filter=True,
    )

    captions = []
    segment_summaries = []
    for seg in segments:
        segment_summaries.append(
            {
                "startMs": int(round(seg.start * 1000)),
                "endMs": int(round(seg.end * 1000)),
                "text": seg.text.strip(),
            }
        )
        if not seg.words:
            continue
        for w in seg.words:
            text = w.word
            if not captions and text.startswith(" "):
                text = text.lstrip()
            captions.append(
                {
                    "text": text,
                    "startMs": int(round(w.start * 1000)),
                    "endMs": int(round(w.end * 1000)),
                    "timestampMs": int(round(((w.start + w.end) / 2.0) * 1000)),
                    "confidence": round(float(w.probability), 4),
                }
            )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "durationSec": round(float(info.duration), 3),
        "language": info.language,
        "segments": segment_summaries,
        "captions": captions,
    }
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Duration: {payload['durationSec']}s | Words: {len(captions)}")
    for s in segment_summaries:
        print(f"  [{s['startMs']/1000:5.2f}s - {s['endMs']/1000:5.2f}s] {s['text']}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Transcribe audio/video ke JSON word timestamps memakai faster-whisper."
    )
    parser.add_argument("audio", type=Path, help="Path ke file audio atau video")
    parser.add_argument(
        "out",
        nargs="?",
        type=Path,
        default=None,
        help="Path output JSON (default: <audio_stem>-words.json di sebelah file input)",
    )
    parser.add_argument("--language", default="id", help="Kode bahasa (default: id)")
    parser.add_argument("--model", default="small", help="Ukuran model whisper (default: small)")
    parser.add_argument("--device", default="cpu", help="Device inferensi (default: cpu)")
    parser.add_argument("--compute-type", default="int8", help="Compute type (default: int8)")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    audio_path = args.audio.resolve()
    if not audio_path.is_file():
        print(f"Error: file input tidak ditemukan: {audio_path}", file=sys.stderr)
        return 1
    out_path = (args.out or (audio_path.parent / f"{audio_path.stem}-words.json")).resolve()
    transcribe(
        audio_path=audio_path,
        out_path=out_path,
        language=args.language,
        model_size=args.model,
        device=args.device,
        compute_type=args.compute_type,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
