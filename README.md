# uziro-workflow

Skill orchestrator produksi video short-form (`9:16` IG Reels, TikTok, YouTube Shorts) untuk channel teknologi & AI dari sudut pandang Software Engineer (`@uziro.id`).

## Fitur Utama

- **4 Fase Terstruktur**: Ideation mingguan 3x/minggu (`under-the-hood`, `hype-vs-reality`, `real-workflow` / `opinion`) → Pre-Production (`/grill-me` wajib) → Post-Production → Cross-Post Publish Kit & Analytics Feedback Loop.
- **Aturan `/grill-me` Bawaan**: wawancara terarah 1 pertanyaan per giliran dengan opsi `(Recommended)` sebelum kunci `brief.md` dan `script.md`.
- **Auto Rough-Cut (`autocut.py`)**: dua tahap (`analyze` → review `roughcut-plan.json` → `apply`), berbasis `faster-whisper` + amplop RMS untuk buang jeda hening, *filler*, dan *suspected retake*, plus polish audio ke `-16 LUFS` (`48 kHz` stereo) dan re-transcribe ke `words.json`.
- **Dynamic Engine Router**: memilih engine editing terbaik per episode (`vertical-video-editing` / HyperFrames, `Remotion`, atau `effects`) + helper B-roll (`live-panel`, `motion-broll`, `object-separation`, `sound-effects`).
- **QA Gate & Cross-Post Kit**: cek `ffprobe`, loudness `-16 LUFS`, safe zone `1080x1920`, cover aman crop `4:5` Instagram feed (`1080x1350`), serta adaptasi caption IG Reels, TikTok, dan YouTube Shorts.

---

## Prasyarat

- **FFmpeg & FFprobe**
  - macOS: `brew install ffmpeg`
  - Ubuntu/Debian: `sudo apt install ffmpeg`
  - Arch Linux: `sudo pacman -S ffmpeg`
- **Python 3.10+** (opsional [`uv`](https://docs.astral.sh/uv/) untuk setup venv cepat)

---

## Instalasi di Laptop

### Opsi 1 — Via `skills` CLI
```bash
npx skills add <GITHUB_USER>/uziro-workflow
```
Lalu siapkan Python dependencies untuk `transcribe.py` & `autocut.py`:
```bash
uv pip install -r requirements.txt
# atau: pip install -r requirements.txt
```

### Opsi 2 — Clone + `install.sh` (Recommended untuk full setup)
```bash
git clone https://github.com/<GITHUB_USER>/uziro-workflow.git
cd uziro-workflow

# Install global ke Antigravity (~/.gemini/config/skills/) + buat .venv lokal:
./install.sh --global --with-venv

# Atau install khusus ke 1 project/workspace tertentu:
./install.sh --project /path/to/your-video-workspace --with-venv
```

*(Tambahkan flag `--claude` jika ingin sekalian symlink ke `~/.claude/skills/uziro-workflow`.)*

---

## Mengaktifkan Aturan `/grill-me` Secara Global / Workspace

Salin isi [`rules/grill-me.md`](rules/grill-me.md) ke file instruksi agen Anda (`AGENTS.md` workspace, `~/.gemini/GEMINI.md`, atau `~/.claude/CLAUDE.md`) agar pola 1 pertanyaan per giliran dengan opsi `(Recommended)` selalu aktif di luar skill ini juga.

---

## Cara Pakai Cepat

1. **Sabtu — Pre-Production (Batch Ide & Script)**:
   - Prompt ke agent: *"Pakai uziro-workflow, siapin 3 ide & script buat minggu ini"* (atau untuk 1 topik tertentu).
   - Agent menjalankan `init_episode.py`, mewawancarai Anda via `/grill-me`, lalu mengisi `content/<tanggal>-<slug>/brief.md` & `script.md` dan berhenti menunggu approval.
2. **Minggu — Rekam Talking-Head**:
   - Rekam video portrait `1080x1920`, simpan ke `content/<tanggal>-<slug>/raw/raw.mp4`.
3. **Senin–Kamis — Auto Rough-Cut, Edit & QA**:
   - Prompt ke agent: *"Lanjut produksi `content/<tanggal>-<slug>`"*.
   - Agent menjalankan `autocut.py analyze`, minta review `roughcut-plan.json`, jalankan `autocut.py apply`, susun `shots.json` berbasis `words.json`, rakit via engine terpilih, lalu jalankan QA gate sebelum mengeluarkan `out/final.mp4`, `out/cover.png`, dan `publish.md`.
