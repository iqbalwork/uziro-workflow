# QA Checklist — Gate Sebelum Render Final Dinyatakan Selesai

Setiap episode `@uziro.id` wajib lolos checklist teknis dan editorial di bawah sebelum dikirim ke Checkpoint 4 (Review User) dan sebelum membuat `publish.md` final.

---

## 1. Spesifikasi Video (`ffprobe`)

Jalankan dan pastikan output sesuai:
```bash
ffprobe -v error -show_entries stream=codec_type,codec_name,width,height,pix_fmt,r_frame_rate,sample_rate,channels -show_entries format=duration,bit_rate -of json <episode>/out/final.mp4
```

- [ ] **Resolusi**: `1080 x 1920` (9:16 portrait, tanpa letterbox hitam).
- [ ] **Codec video**: `h264`, `pix_fmt: yuv420p` (kompatibel di semua HP & upload IG/TikTok/Shorts).
- [ ] **Codec audio**: `aac`, stereo atau mono konsisten (`44100` / `48000 Hz`).
- [ ] **Durasi**: sesuai target script (umumnya `35s – 80s`), tidak ada tail hitam/hening panjang di akhir.

---

## 2. Audio & Loudness (`ffmpeg`)

Ukur loudness terintegrasi dan true peak pada `out/final.mp4`:
```bash
ffmpeg -nostats -i <episode>/out/final.mp4 -filter_complex ebur128=peak=true -f null - 2>&1 | tail -n 15
```

- [ ] **Integrated loudness (`I`)**: sekitar **`-16.0 LUFS`** (rentang aman `-17.5` sampai `-14.5 LUFS`).
- [ ] **True peak**: **`<= -1.5 dBFS`** (tidak clipping).
- [ ] **Keseimbangan SFX**: suara SFX transisi/hit terasa renyah tapi tidak pernah menenggelamkan vokal.
- [ ] **Pacing audio**: tidak ada dead air / jeda diam lebih dari `0.5 detik` kecuali memang jeda dramatis yang disengaja.

---

## 3. Visual Spot-Check & Contact Sheet

Render contact sheet 6 frame (awal hook `0.5s`, plus `15%`, `35%`, `55%`, `75%`, `95%` durasi) ke `<episode>/out/qa-contact-sheet.jpg`, lalu inspect dengan `read_file`:

```bash
DUR=$(ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 <episode>/out/final.mp4)
ffmpeg -y -loglevel error -i <episode>/out/final.mp4 -vf "select='gt(t,0.4)*not(mod(n,max(1,floor(30*${DUR}/6))))',scale=360:640,tile=3x2" -frames:v 1 <episode>/out/qa-contact-sheet.jpg
```
*(Alternatif presisi tanpa shell substitution: ambil 5–6 timestamp eksplisit `-ss 0.5`, `-ss 10`, dll lalu gabung atau inspect satu-satu.)*

Periksa hal berikut dari hasil gambar:
- [ ] **Hook frame (`0.5s`)**: ada elemen visual/teks kuat, bukan muka diam polos.
- [ ] **Safe zone 9:16**: tidak ada judul/caption di `y < 200px`, `y > 1570px`, atau `x > 930px`.
- [ ] **Face-safe framing**: wajah tidak terpotong di panel `stacked-split`, mata di sepertiga atas area wajah.
- [ ] **Keterbacaan caption**: kontras tinggi terhadap background, ukuran cukup terbaca di layar HP kecil, tidak menabrak wajah/mulut.
- [ ] **Sinkronisasi**: sampel kata di caption cocok dengan timeline `words.json`.

---

## 4. Cover Check (`out/cover.png`)

- [ ] Resolusi `1080 x 1920`.
- [ ] Judul cover + wajah masuk aman di **crop tengah 4:5 (`1080 x 1350`, yaitu `y: 285 – 1635 px`)** sehingga tidak terpotong di grid profil Instagram.
