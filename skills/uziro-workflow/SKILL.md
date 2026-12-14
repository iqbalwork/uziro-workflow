---
name: uziro-workflow
description: End-to-end production workflow for @uziro.id short-form tech & AI videos (9:16 IG Reels, TikTok, YouTube Shorts) from a Software Engineer's perspective. Covers weekly ideation, /grill-me pre-production, script & brief drafting, transcript-based auto rough-cut (autocut.py), dynamic engine routing (Remotion, vertical-video-editing, effects, live-panel, motion-broll, sound-effects), QA gate, and cross-post publish kit. Use when planning, scripting, cutting, editing, reviewing, or publishing uziro.id content.
---

# uziro-workflow

SOP produksi video end-to-end untuk channel `@uziro.id` (niche teknologi & AI dari sudut pandang Software Engineer, format default **9:16 portrait `1080x1920`**, target **3x seminggu**: Senin, Rabu, Jumat).

Skill ini berperan sebagai **orchestrator**: menjaga konsistensi brand, memaksa kejelasan angle sebelum rekaman, mengotomasi rough-cut berbasis transcript, lalu merutekan proses editing ke engine dan helper skill yang paling tepat per episode.

> **Lokasi script & Python**: `<skill_dir>` adalah folder tempat `SKILL.md` ini berada. Gunakan binary Python yang sudah terpasang dependency (`faster-whisper`, `numpy`): prioritaskan `<workspace>/.venv/bin/python`, lalu `<repo_skill>/.venv/bin/python` (yang dibuat oleh `install.sh --with-venv`), atau `python3` di `PATH`.

---

## 1. Aturan Interaksi (`/grill-me` Protocol)

Setiap kali lo perlu bertanya, klarifikasi, atau meminta keputusan dari user di fase mana pun:
1. **Cari fakta di workspace dulu** (`content/backlog.md`, `brief.md`, `words.json`, `AGENTS.md`) sebelum bertanya. Jangan tanya hal yang bisa dicek sendiri.
2. **Satu pertanyaan per giliran.** Jangan pernah menumpuk beberapa pertanyaan sekaligus.
3. **Gunakan tool `ask_question`** dengan opsi pertama berawalan `(Recommended)`. Jika sesi berjalan headless dan `ask_question` tidak tersedia/auto-skip, ajukan satu pertanyaan tersebut lewat teks biasa beserta rekomendasinya.
4. **Kapan wajib vs opsional**:
   - **Wajib** di **Fase 1 (Pre-Production)** sebelum menulis `brief.md` & `script.md` final.
   - **Kondisional/Opsional** di **Fase 2 (Post-Production)** hanya jika ada ambiguitas: segmen `suspected_retake` di rough-cut, pilihan engine/gaya B-roll, atau revisi hasil QA.

---

## 2. Checkpoints Wajib (Human-in-the-Loop)

Jangan melompati checkpoint ini:
1. **Checkpoint 1 — Approve `brief.md` & `script.md`**: berhenti setelah draft selesai. Jangan lanjut ke produksi sebelum user setuju (rekam ulang setelah script berubah itu mahal).
2. **Checkpoint 2 — Tunggu `raw/raw.mp4`**: user rekam talking-head sendiri (`9:16`, mic bersih). Jangan pakai TTS kecuali diminta eksplisit.
3. **Checkpoint 3 — Approve `raw/roughcut-plan.json`**: tampilkan tabel `KEEP` vs `DROP` (terutama jika ada `suspected_retake` atau potongan ragu) sebelum menjalankan `autocut.py apply`.
4. **Checkpoint 4 — Review QA (`out/final.mp4`)**: jalankan seluruh gate di `references/qa-checklist.md` dan laporkan hasilnya ke user sebelum finalisasi `publish.md`.

---

## 3. Fase 0 — Weekly Batch & Ideation

Dipakai saat user ingin merencanakan konten mingguan (mis. *"siapin 3 ide/script minggu ini"*):
1. Baca `content/backlog.md` (jika belum ada, `init_episode.py` otomatis membuatnya dari `templates/backlog.md`) dan cek `analytics.md` dari 1–3 episode terakhir untuk melihat topik/hook yang performanya bagus.
2. Terapkan rotasi mingguan 3x:
   - **Senin (`under-the-hood`)**: bedah cara kerja sistem/arsitektur AI/dev tools secara teknis.
   - **Rabu (`hype-vs-reality`)**: cek fakta rilis model/tool baru — apa yang benar-benar berubah untuk workflow dev vs sekadar demo marketing.
   - **Jumat (`real-workflow` / `opinion`)**: demo build nyata, trade-off engineering, atau opini tajam soal karier/praktik SE.
3. Ajukan pilihan topik ke user satu per satu via `/grill-me` bila belum ada topik yang dikunci, lalu lanjutkan ke Fase 1 untuk setiap episode yang dipilih.

---

## 4. Fase 1 — Pre-Production (Wajib `/grill-me`)

1. Baca `references/brand.md`, `references/hook-formulas.md`, dan `references/engine-router.md`.
2. Scaffold folder episode baru dari root workspace video (otomatis membuat `content/backlog.md` jika belum ada):
   ```bash
   python3 <skill_dir>/scripts/init_episode.py <slug> --pillar <pillar> --title "<judul>"
   ```
   Folder terbuat di `content/<YYYY-MM-DD>-<slug>/` berisi `brief.md`, `script.md`, `shots.json`, `publish.md`, `analytics.md`, serta subfolder `raw/`, `assets/`, `out/`.
3. **Jalankan sesi `/grill-me` (3–5 pertanyaan terarah, 1 per giliran)**:
   - **Tesis SE**: Insight teknis / *aha moment* apa yang bikin Software Engineer ngeh atau beda dari konten hype biasa?
   - **Audiens**: Ditujukan ke siapa spesifiknya (junior/mid SE, backend/fullstack, builder AI)?
   - **Bukti visual**: Apa bukti konkret yang bakal ditunjukin di B-roll (screen recording terminal/IDE, diagram arsitektur, benchmark, potongan docs/code)?
   - **Hook 0–2s & CTA**: Pola hook mana dari `references/hook-formulas.md` yang paling nendang, dan CTA apa yang paling natural (save/comment/follow)?
4. Isi `brief.md` termasuk **rekomendasi engine utama + helper skill** sesuai `references/engine-router.md` dan daftar aset yang perlu disiapkan user/AI.
5. Tulis `script.md`:
   - Berikan **3 opsi hook (0–2 detik)** beserta pasangan visual hook-nya (larangan buka dengan talking-head statis).
   - Target durasi bicara **45–75 detik** (~110–170 kata bahasa Indonesia santai dev).
   - Terapkan prinsip anti-AI-slop dari `references/brand.md` (atau baca skill `humanizer` bila perlu): kalimat pendek, konkret, bahasa sehari-hari engineer, nol klise pembuka seperti *"Di era digital saat ini..."*.
6. Update status episode di `content/backlog.md` menjadi `scripted`.
7. Berikan **checklist rekaman singkat** ke user:
   - Format `1080x1920` (atau 4K portrait), 30/60 fps.
   - Sisakan ruang kosong di atas kepala untuk judul/hook super, mata di sepertiga atas frame.
   - Gunakan mic clip-on/eksternal; kalau salah ucap, diam 1 detik lalu ulang kalimat utuh dari awal kalimat (biar `autocut.py` gampang deteksi retake).
   - Simpan hasil rekaman ke `<episode>/raw/raw.mp4`.
8. **STOP (Checkpoint 1 & 2)** tunggu approval script & file `raw/raw.mp4`.

---

## 5. Fase 2 — Post-Production (Router Dinamis)

Jalankan begitu `<episode>/raw/raw.mp4` tersedia:

### Step 2.1 — Transcribe & Analyze Rough-Cut
```bash
<python_venv> <skill_dir>/scripts/autocut.py analyze <episode>/raw/raw.mp4
```
- Script akan mengekstrak audio, menjalankan `<skill_dir>/scripts/transcribe.py` jika belum ada JSON transkrip, menganalisis amplop RMS untuk jeda/hening, menandai `filler` murni dan `suspected_retake`, lalu menulis `<episode>/raw/roughcut-plan.json`.
- Tampilkan ringkasan tabel `KEEP` vs `DROP` dan estimasi penghematan durasi ke user.
- **Checkpoint 3**: Minta konfirmasi user (gunakan `/grill-me` jika ada segmen `suspected_retake` atau potongan yang ambigu). User boleh mengedit flag `"keep": true/false` di `roughcut-plan.json` sebelum eksekusi.

### Step 2.2 — Apply Rough-Cut & Re-Transcribe Final
```bash
<python_venv> <skill_dir>/scripts/autocut.py apply <episode>/raw/roughcut-plan.json --out <episode>/aroll.mp4
```
- Menghasilkan `<episode>/aroll.mp4` (sudah dipotong + polish audio `-16 LUFS` 48 kHz stereo), `<episode>/aroll.wav`, dan `<episode>/words.json` (timestamp per kata yang presisi setelah pemotongan).
- **Semua timing edit (`shots.json`, caption, B-roll, SFX) wajib mengacu ke `words.json`**, bukan perkiraan waktu manual.

### Step 2.3 — Engine Routing & Edit Plan (`shots.json`)
1. Baca `references/engine-router.md` dan `brief.md`. Pilih:
   - **Engine utama**: `vertical-video-editing` (HyperFrames), `Remotion`, atau `effects`.
   - **Helper visual**: `live-panel` (diagram arsitektur/terminal animasi), `motion-broll` (transisi satu bentuk), `object-separation` (masking subjek), `image-generator` (aset gambar), atau screen recording di `<episode>/assets/`.
   - Jika ada pilihan gaya yang belum jelas di `brief.md`, tanyakan 1 per 1 lewat `/grill-me`.
2. Lengkapi `<episode>/shots.json` berpatokan pada `words.json`:
   - **0–2 detik**: Engineered hook (judul besar + pattern interrupt / split / zoom, bukan wajah diam polos).
   - **Variasi ritme**: pecah talking-head dengan `stacked-split`, `full-broll`, atau motion graphic; potong non-metronomik mengikuti penekanan kalimat (minimal ada perubahan visual setiap 2–4 detik).
   - **Safe zone 9:16**: cek batas di `references/brand.md`.

### Step 2.4 — Build & Sound Mix
1. Baca `SKILL.md` dari engine & helper skill yang dipilih sebelum menulis kode komposisi.
2. Terapkan token warna, font, dan aturan caption dari `references/brand.md`.
3. Cek `AGENTS.md` workspace jika ada override binary/venv lokal (mis. path Chromium untuk `live-panel` atau venv `effects`).
4. Tambahkan layer SFX (whoosh transisi, click UI, subtle impact di hook/keyword) menggunakan skill `sound-effects` atau mixing `ffmpeg` langsung, menjaga loudness akhir di **-16 LUFS** (±1.5 LU) dengan true peak **<= -1.5 dBFS**.
5. Render hasil final ke `<episode>/out/final.mp4` (`1080x1920`, `h264`, `yuv420p`, `aac`).

### Step 2.5 — QA Gate
1. Jalankan seluruh pemeriksaan di `references/qa-checklist.md` (`ffprobe`, pengukuran loudness `ebur128`, render contact sheet 6 frame, verifikasi safe zone & face-safe framing).
2. Inspect visual contact sheet via `read_file` (jika berupa gambar PNG/JPG) untuk memastikan caption terbaca, wajah tidak terpotong, dan tidak ada overlap UI sosmed.
3. **Checkpoint 4**: Laporkan hasil QA (termasuk durasi, dimensi, LUFS, dan temuan visual) ke user untuk review/approval sebelum masuk Fase 3.

---

## 6. Fase 3 — Publish Kit & Feedback Loop

1. Buat `<episode>/out/cover.png` (`1080x1920`) dari frame terbaik atau desain cover khusus: pastikan **judul cover + wajah** sepenuhnya berada di dalam area crop tengah **4:5 (`1080x1350`, y=285..1635)** agar tidak terpotong di grid profil Instagram.
2. Lengkapi `<episode>/publish.md`:
   - 3 opsi judul cover singkat (maks 5–7 kata).
   - Adaptasi caption, hook teks baris pertama, CTA/pinned comment, dan keyword/hashtag terpisah untuk **Instagram Reels** (utama), **TikTok**, dan **YouTube Shorts**.
3. Update status episode di `content/backlog.md` ke `edited` (lalu `published` setelah tayang).
4. Setelah 24 jam / 7 hari tayang, bantu user mengisi `<episode>/analytics.md` dan rangkum 1–2 insight ke `content/backlog.md` sebagai bahan grooming episode minggu berikutnya.
