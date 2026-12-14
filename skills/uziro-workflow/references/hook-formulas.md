# Hook Formulas — Konten Tech & SE (0–2 Detik)

Aturan keras: **jangan pernah buka video dengan talking-head diam tanpa teks/gerak, dan jangan mulai dengan basa-basi ("Halo guys", "Pernah nggak sih kalian...")**. Hook harus mengunci perhatian dalam **2 detik pertama** secara verbal + visual sekaligus.

---

## 1. Contrarian SE Take (Mematahkan Opini Populer)
Cocok untuk pilar `opinion` dan `hype-vs-reality`.
- **Struktur**: `[Klaim populer] itu salah/jebakan — ini yang kejadian di production.`
- **Contoh**: *"AI coding agent nggak bikin junior dev punah, tapi bikin code review makin brutal."*
- **Visual hook**: Headline card besar di tengah dengan 1 kata disorot amber (`BRUTAL`), lalu cut cepat ke split talking-head di detik `1.2s`.

## 2. Under-the-Hood Reveal (Bongkar Mekanisme)
Cocok untuk pilar `under-the-hood`.
- **Struktur**: `Kebanyakan orang kira [X] itu magic, padahal isinya cuma [mekanisme sederhana/nyata].`
- **Contoh**: *"Di balik 'memory' AI chat yang katanya pinter itu, sebenernya cuma tiga trik database ini."*
- **Visual hook**: Potongan diagram `live-panel` / JSON payload zoom-in di atas, talking-head di bawah (`stacked-split`) sejak frame 0.

## 3. Production Pain / Bug Nyata
Cocok untuk pilar `real-workflow` dan `under-the-hood`.
- **Struktur**: `Gw habis buang [waktu/uang] gara-gara satu asumsi salah tentang [teknologi].`
- **Contoh**: *"Tagihan API LLM gw tembus sejuta semalam gara-gara lupa satu parameter ini."*
- **Visual hook**: Screenshot log error / billing spike dengan bounding box merah/amber + SFX impact halus, lalu zoom ke muka pembicara.

## 4. Benchmark / Bukti Duluan (Show, Don't Tell)
Cocok untuk pilar `hype-vs-reality` dan `real-workflow`.
- **Struktur**: `Gw tes [Model/Tool A] vs [B] di repo beneran — hasilnya di luar dugaan.`
- **Contoh**: *"Katanya model baru ini 2x lebih cepet buat refactor TypeScript. Ini hasil run di 40 file beneran."*
- **Visual hook**: Angka perbandingan kontras tinggi (`42s` vs `19s` atau `PASS` vs `FAIL`) + terminal output di paruh atas.

## 5. Anti-Pattern Warning ("Berhenti Lakuin Ini")
Cocok untuk pilar `real-workflow` dan `opinion`.
- **Struktur**: `Kalau lo masih [kebiasaan dev], codebase lo bakal [konsekuensi teknis].`
- **Contoh**: *"Berhenti copy-paste snippet AI tanpa cek dependency-nya — lihat apa yang baru kejadian di npm."*
- **Visual hook**: Kode merah (diff/warning) di belakang kepala (`effects`) atau overlay card `DON'T DO THIS`, diikuti cut cepat `0.4s`.

## 6. Curiosity Loop Teknis
Cocok untuk pilar `under-the-hood`.
- **Struktur**: `Kenapa [fenomena teknis aneh] bisa kejadian padahal [kondisi normal]?`
- **Contoh**: *"Kenapa LLM bisa jago bikin kode React tapi sering ngaco pas ngitung huruf di kata 'strawberry'?"*
- **Visual hook**: Teks pertanyaan besar dengan kata kunci disorot cyan + ilustrasi tokenisasi singkat di 1.5 detik pertama.

---

## Checklist Validasi Hook di `script.md`
- [ ] Bisa dibaca dalam **<= 2.5 detik** (sekitar 6–11 kata).
- [ ] Mengandung konteks spesifik SE/teknologi (bukan hook clickbait umum).
- [ ] Punya pasangan visual konkret di frame `0.0s` (teks super, split B-roll, card, atau `effects`).
- [ ] Langsung nyambung ke kalimat setup tanpa jeda sapaan.
