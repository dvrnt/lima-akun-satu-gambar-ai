# Satu Gambar AI, Lima Akun

**[Buka grafik interaktif](index.html)** di peramban. Pilih **English** untuk tampilan bahasa Inggris. Grafik, teks asli, font, dan foto tertanam dalam satu berkas. Tidak perlu memasang apa pun atau menjalankan server. Hanya tautan ke Threads yang memerlukan internet.

**Untuk telaah redaksi.** Nama akun, foto, teks, dan tautan asli ada di berkas ini. Jangan menerbitkannya sebagai daftar akun palsu atau bukti pengelola yang sama.

**Versi cetak:** [PNG 2160 × 2700](infografik.png) · [PDF satu halaman](infografik.pdf) · [SVG yang bisa disunting](infografik.svg). SVG menyertakan Lora dan PT Sans. Untuk tata letak tetap gunakan PNG atau PDF.

## Membaca grafik

- Semua akun bergabung pada **April 2026**. Keterangan *Joined* hanya mencantumkan bulan dan tahun. Angka 1 pada tanggal awal bulan di lembar kerja bukan tanggal registrasi yang terkonfirmasi.
- Lima berkas JPEG 640 × 640 piksel dalam arsip identik hingga setiap byte. Pilih potret untuk melihat catatan pencahayaan dan latar belakang. Keterangan tentang deteksi SynthID berasal dari laporan pengguna, bukan kolom SynthID pada data Threads atau pengujian baru. Foto yang tersimpan tidak menunjukkan kapan foto itu mulai dipakai.
- **2.262 dari 2.292 unggahan (98,7%)** memiliki teks yang cocok dengan setidaknya satu akun lain dari lima akun ini dalam selang paling lama 48 jam. Batang menunjukkan jumlah, bukan persentase. Semua batang memakai skala 0 sampai 730. Merah menunjukkan jumlah kecocokan terbanyak dan abu-abu adalah latar skala, bukan jumlah unggahan yang tidak cocok. Setiap ID hanya dihitung sekali di grafik ini meskipun ada banyak pasangan.
- **32 teks** muncul persis sekali pada setiap akun. Pilih tanggal atau panah untuk membaca teks utuh dan melihat waktunya dalam WIB. Ada dua teks pada 23 Juli. Klik jam untuk membuka tautan asli. Tautan berasal dari arsip, bukan hasil pemeriksaan ketersediaan terkini. Untuk **31 teks pada 30 tanggal**, lima unggahan muncul dalam paling lama lima menit. Satu teks lainnya, 27 Agustus, berselang 332 detik. Contoh awal sesuai dengan poster: 1 Agustus, 09:22:00 sampai 09:22:34 WIB.
- Ubah **akun acuan** untuk membandingkan setiap pasangan akun. Teks unik menghitung isi yang berbeda. Pasangan unggahan menghitung semua kombinasi dua ID yang memenuhi syarat. Satu teks yang diunggah dua dan tiga kali oleh dua akun dalam 48 jam menghasilkan satu teks unik dan enam pasangan. Jadi, 21.484 pasangan bukan 21.484 unggahan berbeda.

| Akun | Unggahan | Cocok dengan ≥1 akun lain | Teks unik bersama acuan | Pasangan ≤48 jam | Peristiwa bersama |
|---|---:|---:|---:|---:|---:|
| @mumaistiyah | 600 | 589 | Acuan | Acuan | Acuan |
| @diancahya583 | 730 | 722 | 106 | 21.484 | 3 |
| @fadzillacandrasari | 570 | 565 | 77 | 13.445 | 0 |
| @jalanbersama889 | 318 | 313 | 73 | 5.751 | 10 |
| @kadepanadia | 74 | 73 | 58 | 58 | 3 |

## Metode dan sumber lokal

1. Riwayat dari lima berkas di `../profil_threads_json/`, 22 April hingga 4 September 2026. Waktu lokal dicocokkan dengan waktu Unix dan ID diperiksa agar tidak terhitung ganda. Cakupan sebagian akun tidak lengkap. Bulan diperiksa dengan lembar `joined_dates` di `../threads_joined_dates_2026.xlsx`.
2. Teks harus berisi sedikitnya 40 karakter setelah tagar disisihkan dan spasi tepi dihapus untuk **uji panjang saja**. Kecocokan kemudian memakai seluruh isi asli, termasuk tagar, spasi, kapitalisasi, dan tanda baca. Urutan akun yang terbit pada detik yang sama tidak menunjukkan siapa yang lebih dulu. Kecocokan tidak berarti isinya benar atau dikarang dengan AI.
3. Sepuluh hitungan pasangan cocok dengan tabel jaringan di `../viz_network/index.html`. Peristiwa serentak dihitung dari keikutsertaan bersama pada data peristiwa di berkas itu. Dalam jaringan Threads yang lebih luas, sedikitnya tiga akun memakai penanda yang sama (tagar, slogan, atau teks) dengan jeda antarunggahan berurutan paling lama satu detik. Rangkaian yang berbagi unggahan digabung. Ini **bukan** ukuran lima menit atau 48 jam. Baris terhadap @mumaistiyah diperiksa dengan `../viz_network/mumaistiyah_similarity.csv`.
4. Lima foto di `../threads_images_1026/` identik. Satu salinan asli disimpan di [data/profil.jpg](data/profil.jpg). Pada `../20261226 - Account Analysis.xlsx`, lembar Threads_Target baris 203, 244, 358, 384 dan 488, tertulis DETECTED, **gemini3** dan skor Hive AI **0,999**. Label itu mengenai foto profil, bukan teks atau lampiran. Kelimanya tidak bisa dianggap sebagai lima uji independen. Tidak ada sidik berkas masukan detektor pada catatan itu. SHA-256 dari kelima JPEG lokal berbeda dari yang tertera di Metadata Berkas pada `../Penelusuran_Sumber_Foto_Profil.xlsx`. Model yang benar-benar menghasilkan gambar **belum terverifikasi**. Tidak ada foto yang diunggah atau diuji ulang lewat layanan eksternal.

## Merakit dan memeriksa

Sumber tampilan: [HTML](src/story.html), [JavaScript](src/story.js), [kit dan tipografi](design/README.md). Data tersaring: [comparison.json](data/comparison.json). Jangan menyunting berkas keluaran secara langsung.

Dengan Python 3.11+ dari folder ini:

    python -B src/build.py

Untuk mencetak dan memeriksa, gunakan Playwright dengan Chromium lokal dan Pillow:

    python -B src/poster.py
    python -B src/verify.py

Untuk mengekstrak ulang atau membandingkan dengan arsip redaksi, diperlukan juga openpyxl dan berkas sumber di atas:

    python -B src/extract.py
    python -B src/build.py
    python -B src/poster.py
    python -B src/verify.py --archive

Pemeriksaan mencakup reproduksi statistik dan foto, 32 teks beserta 160 tautan dari arsip, lima pilihan acuan, dua bahasa, 17 lebar layar (320 hingga 1.920 piksel), pembesaran potret, akses papan ketik, kontras, tidak adanya permintaan jaringan otomatis, dan berkas cetak. Ketersediaan unggahan di situs Threads tidak diuji.
