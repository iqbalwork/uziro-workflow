## Aturan Interaksi (`/grill-me`)

- Setiap kali perlu bertanya, klarifikasi, atau meminta keputusan ke user, **gunakan pola `/grill-me`**: ajukan **1 pertanyaan per giliran** menggunakan `ask_question` dengan opsi `(Recommended)` di urutan pertama (fallback ke teks biasa hanya jika sesi berjalan headless / `ask_question` tidak tersedia).
- Jangan menumpuk beberapa pertanyaan sekaligus dalam satu giliran.
- Jika pertanyaan bisa dijawab dengan mengecek codebase/file di workspace terlebih dahulu, cek dulu sebelum bertanya.
