# Engine Router — Pemilihan Engine & Helper per Episode

Skill `uziro-workflow` menggunakan **router dinamis**: pilih engine utama sesuai karakteristik episode di `brief.md`, bukan memaksakan satu tool untuk semua jenis video.

---

## 1. Matriks Pemilihan Engine Utama

| Kondisi Episode di `brief.md` | Engine Utama | Skill yang Diaktifkan | Kenapa Dipilih |
|---|---|---|---|
| **Talking-head + banyak B-roll** (screen recording, screenshot, stacked split, editorial headline card, pacing cepat ala creator-grade) | **HyperFrames** | `vertical-video-editing` (+ `hyperframes-cli`) | Punya grammar `stacked-split`, seam caption, paper/dark editorial look, dan anti-jitter camera moves bawaan. |
| **Serial bertemplate konsisten / heavy UI & data animation** (grafik benchmark, perbandingan kode, overlay React reusable antar episode) | **Remotion** (`remotion/`) | `remotion-best-practices`, `remotion-captions`, `remotion-render` | Berbasis React/TS, paling enak buat komponen template yang diulang tiap minggu. |
| **Dominan talking-head penuh + efek nempel ke pembicara** (teks di belakang kepala, face-tracking spotlight/orbit, checklist/iMessage pop-up) | **Claude Video Effects** | `effects` | Efek *face tracking* berbasis `mediapipe` dan overlay dinamis di atas talking-head. |
| **Episode tanpa wajah (faceless explainer / arsitektur murni)** — pengecualian jika suatu minggu tidak sempat rekam muka | **Live Panel / Stickman / Explainroo** | `live-panel`, `directing-stickman-videos`, `explainroo` | Cepat menghasilkan visual arsitektur atau explainer tanpa footage kamera. |

> **Portabilitas runtime**:
> - Sebelum memanggil engine eksternal, cek ketersediaan binary/venv di workspace aktif (`AGENTS.md`, `tools/`, `.venv/`, `remotion/`, atau `PATH`).
> - Jika memilih `vertical-video-editing`, pastikan `npx hyperframes --version` tersedia. Jika tidak tersedia dan ingin render offline penuh tanpa install baru, jatuhkan pilihan ke **Remotion** atau gabungkan **effects** + **ffmpeg**.

---

## 2. Matriks Helper Skill (B-Roll, Masking, Audio)

Boleh dikombinasikan lintas engine apa pun:

| Kebutuhan di `shots.json` | Helper Skill / Tool | Output yang Dihasilkan |
|---|---|---|
| Diagram sistem, alur AI agent, arsitektur microservices, terminal log animasi | `live-panel` | Klip MP4 animasi dashboard/arsitektur dari 1 file JSON (`terminal-dark` cocok dengan brand `#0D1117`) |
| B-roll animasi konsep abstrak (one-shape morphing mengikuti kata) | `motion-broll` | Klip motion graphics sinkron `words.json` |
| Subjek talking-head mau ditaruh di depan teks/grafik (rotoscope/masking) | `object-separation` atau `effects` | Mask / video subjek terpisah (SAM 2 atau mediapipe) |
| Ilustrasi thumbnail / visual metafora khusus | `image-generator` | PNG aset di `<episode>/assets/` |
| Whoosh, click, riser, impact + mixing `-16 LUFS` | `sound-effects` atau `ffmpeg` filter chain | Master audio bersih & terukur |

---

## 3. Discovery Path & Environment

- **Python venv untuk `autocut.py` & `transcribe.py`**: cek berurutan `<workspace>/.venv/bin/python` → `<skill_repo>/.venv/bin/python` → `python3` di `PATH`.
- **Browser / Chromium untuk renderer HTML (`live-panel` / `lemo-opuscar`)**: cek variabel env `PLAYWRIGHT_CHROME`, `CHROME_PATH`, atau instruksi di `AGENTS.md` workspace aktif sebelum mengunduh browser baru.
- **Venv helper skill** (mis. `claude-video-effects` atau `sound-effects`): cek di `tools/<repo>/.venv` workspace aktif sesuai `AGENTS.md` masing-masing.
