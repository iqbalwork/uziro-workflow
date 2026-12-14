# Brand Kit — @uziro.id (Dev-Editorial Default)

Dokumen ini adalah design system & voice guide default untuk konten `@uziro.id`. Ubah token di sini kapan saja kalau arah visual channel berevolusi.

---

## 1. Persona & Sudut Pandang

- **Identitas**: Software Engineer yang bahas AI & teknologi dari kacamata praktisi engineering — bukan tech news anchor dan bukan AI hype-man.
- **Prinsip isi**:
  - Selalu tanya: *"Di balik layar ini jalan gimana, dan efek nyatanya ke kerjaan dev sehari-hari apa?"*
  - Jujur soal trade-off (latency, biaya token, maintainability, vendor lock-in, edge case production).
  - Satu ide tajam per video. Jangan memadatkan 5 topik ke dalam 60 detik.
- **Bahasa & Tone**:
  - Bahasa Indonesia santai ala dev sehari-hari (`gw`/`lo` atau natural conversational sesuai skrip, istilah teknis Inggris tetap dipakai apa adanya tanpa diterjemahkan kaku: *context window, latency, prompt injection, CI/CD*).
  - Kalimat pendek, langsung ke poin.

### Frasa Terlarang (AI Slop)
Jangan pernah pakai pembuka atau klise seperti:
- *"Di era digital / teknologi yang berkembang pesat saat ini..."*
- *"Apakah kamu tahu bahwa AI akan menggantikan..."*
- *"Game changer!", "Revolusioner!", "Mind-blowing!"* tanpa bukti konkret.
- *"Kesimpulannya, mari kita sambut masa depan..."*

---

## 2. Empat Pilar Konten & Jadwal 3x/Minggu

| Hari | Pilar (`--pillar`) | Fokus | Ciri Visual Utama |
|---|---|---|---|
| **Senin** | `under-the-hood` | Cara kerja teknis (agent loop, RAG, quantization, compiler, protocol) | Talking-head + `live-panel` / diagram arsitektur / `motion-broll` |
| **Rabu** | `hype-vs-reality` | Bedah rilis model/tool/framework baru: fakta vs gimmick marketing | Stacked split: talking-head + screenshot benchmark/docs/UI nyata |
| **Jumat** | `real-workflow` / `opinion` | Demo build nyata, post-mortem bug, atau opini karier & engineering practice | Screen recording IDE/terminal atau full talking-head + `effects` |

---

## 3. Visual Tokens (Dark-Tech Editorial)

| Token | Hex | Fungsi |
|---|---|---|
| `--bg-dark` | `#0D1117` | Background utama B-roll / card gelap (nuansa terminal/GitHub dark) |
| `--bg-surface` | `#161B22` | Kartu kode, terminal panel, badge container |
| `--bg-paper` | `#F4F1EA` | Interstitial card kontras tinggi / quote card / editorial highlight |
| `--text-light` | `#F3F4F6` | Teks utama di atas background gelap & overlay talking-head |
| `--text-dark` | `#111318` | Teks utama di atas kartu terang (`--bg-paper`) |
| `--muted` | `#8B949E` | Label metadata, sub-caption, line numbers |
| `--accent-primary` | `#38BDF8` | Highlight kata kunci teknis, diagram aktif, link/tag |
| `--accent-warn` | `#F59E0B` | Peringatan, myth-busting, bottleneck, trade-off |
| `--accent-pass` | `#22C55E` | Status verified, benchmark menang, test pass |
| `--border-subtle` | `rgba(243, 244, 246, 0.14)` | Garis panel tipis 1px |

---

## 4. Tipografi

- **Display / Headline / Caption Utama**: `Plus Jakarta Sans` atau `Space Grotesk` (Weight 700–800, tracking `-0.02em`).
- **Code / Badge / Metrik / Timestamp**: `JetBrains Mono` (Weight 500–700).
- **Editorial Accent (opsional, maksimal 1 kata per frame)**: `Instrument Serif` Italic untuk kata kontras di headline card.
- Pastikan font ter-bundle lokal di project render atau fallback aman (`Inter`, `system-ui`, `monospace`) agar tidak meleset saat headless render.

---

## 5. Safe Zone 9:16 (`1080x1920`) & Aturan Caption

Untuk menghindari UI overlay TikTok, IG Reels, dan YouTube Shorts:

| Sisi | Zona Terlarang | Area Aman Konten |
|---|---|---|
| **Atas** | `y: 0 – 200 px` | Mulai konten penting di `y >= 200 px` |
| **Bawah** | `y: 1570 – 1920 px` (`350 px` bawah) | Selesaikan subtitle/elemen penting di `y <= 1570 px` |
| **Kanan** | `x: 930 – 1080 px` (`150 px` kanan) | Jaga teks/grafik di `x <= 930 px` |
| **Kiri** | `x: 0 – 60 px` | Margin minimal `60 px` |

**Aturan Caption & Framing:**
- **Posisi caption default**: `y ≈ 1320–1460 px` (di atas zona tombol/deskripsi bawah, tidak menutupi dagu pembicara) atau **seam caption** di garis tengah split-screen (`y ≈ 920–1000 px`).
- **Panjang per beat**: 2–5 kata per layar agar mata langsung tangkap tanpa membaca paragraf.
- **Kontras**: selalu pakai backdrop gelap semi-transparan (`rgba(13, 17, 23, 0.78)`), highlight pill (`#38BDF8` / `#F59E0B`), atau stroke/shadow tebal.
- **Keyword highlight**: maksimal 1 kata kunci per frasa yang diberi warna aksen (`--accent-primary` atau `--accent-warn`).
- **Face-safe framing**: wajah di talking-head tidak boleh terpotong dagu/dahi, mata berada di sepertiga atas area panel pembicara.
- **IG Feed 4:5 Cover Safe Area**: judul & wajah cover wajib masuk kotak tengah `1080x1350` (`y: 285 – 1635 px`).
