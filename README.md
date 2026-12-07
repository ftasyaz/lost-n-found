# Lost & Found

**Temukan kembali barang yang hilang, bantu barang temuan pulang.**

Lost & Found adalah aplikasi web untuk membuat dan menelusuri laporan barang hilang maupun barang temuan. Pengguna dapat mencari laporan, menghubungi pelapor, mengajukan klaim barang temuan, dan memantau laporan melalui dashboard.

Proyek ini dikembangkan sebagai bagian dari tugas akhir mata kuliah **Dasar-Dasar Pemrograman 1 (DDP1), Fakultas Ilmu Komputer, Universitas Indonesia**.

## Fitur

- Registrasi, login, dan logout. Password disimpan sebagai hash; data akun disimpan di `data/users.json`.
- Membuat laporan barang hilang atau barang temuan, termasuk kategori, lokasi, tanggal, deskripsi, kontak, dan foto.
- Menjelajahi laporan serta mencari dan memfilter berdasarkan kata kunci, jenis laporan, dan status.
- Melihat detail laporan barang hilang maupun temuan. Nomor kontak disamarkan untuk pengunjung yang belum login.
- Mengajukan klaim barang temuan dengan akun yang sudah login dan jawaban detail verifikasi yang ditetapkan pelapor.
- Mengelola laporan milik sendiri di dashboard: mengedit, menghapus, dan memperbarui status yang diizinkan.
- Pelapor dapat menerima atau menolak klaim. Setelah klaim disetujui, pelapor dan pengklaim masing-masing mengonfirmasi serah-terima; laporan temuan menjadi selesai setelah keduanya mengonfirmasi.
- Notifikasi dashboard untuk pembaruan klaim dan serah-terima.

Status laporan yang digunakan adalah **Aktif**, **Dalam proses**, **Selesai**, dan **Dibatalkan**. Tidak semua perubahan status tersedia pada setiap tahap; klaim dan konfirmasi serah-terima mengatur alur status laporan temuan.

## Teknologi

| Teknologi | Penggunaan |
|---|---|
| Python | Logika aplikasi |
| Flask | Aplikasi web, routing, sesi, dan blueprint |
| Jinja2, HTML | Template halaman dan struktur antarmuka |
| CSS | Tampilan halaman dan autentikasi |
| SQLite | Laporan, klaim, notifikasi, dan riwayat status |
| JSON | Penyimpanan akun pengguna |

Antarmuka menggunakan template HTML dan elemen HTML yang dirakit dari Python. Tidak ada berkas JavaScript aplikasi di direktori `static/` saat ini.

## Struktur Proyek

```text
lost-n-found/
├── app.py                  # Membuat aplikasi Flask, inisialisasi DB, dan mendaftarkan blueprint
├── auth.py                 # Registrasi, login, dan logout
├── found_page.py           # Daftar/detail barang temuan dan pengajuan klaim
├── home_page.py            # Beranda, katalog laporan, pencarian, dan filter
├── submission.py           # Database, pengiriman laporan, dashboard, notifikasi, dan pengelolaan laporan
├── template.py             # Komponen HTML dan tata letak yang dirakit dengan Python
├── run_submission.py       # Runner tambahan yang mengimpor aplikasi dari app.py
├── requirements.txt        # Dependensi Python yang dipatok versinya
├── lost_found.db           # Database SQLite (dibuat/diinisialisasi aplikasi)
├── data/
│   └── users.json          # Data akun pengguna
├── templates/              # Template Jinja2 untuk autentikasi, laporan, dan dashboard
└── static/
    ├── style.css           # Gaya umum
    ├── auth.css            # Gaya halaman autentikasi
    ├── fonts/              # Font Poppins
    └── uploads/            # Foto laporan yang diunggah
```

## Menjalankan Aplikasi

Pastikan Python tersedia, lalu jalankan dari direktori proyek.

1. Buat dan aktifkan virtual environment:

   ```bash
   python -m venv .venv
   ```

   Windows PowerShell:

   ```powershell
   .venv\Scripts\Activate.ps1
   ```

   Windows Command Prompt:

   ```bat
   .venv\Scripts\activate.bat
   ```

   macOS/Linux:

   ```bash
   source .venv/bin/activate
   ```

2. Pasang dependensi:

   ```bash
   pip install -r requirements.txt
   ```

3. Jalankan aplikasi:

   ```bash
   python app.py
   ```

4. Buka `http://127.0.0.1:5000/` di browser.

`app.py` menginisialisasi tabel SQLite saat aplikasi dimulai. Jangan gunakan server debug Flask untuk deployment publik.

## Catatan Data Lokal

Database SQLite dan `data/users.json` merupakan penyimpanan lokal proyek. Aplikasi menulis data akun ke `data/users.json` dan menyimpan data laporan di `lost_found.db`; folder unggahan juga harus dapat ditulisi. Untuk memulai dari data bersih, cadangkan dahulu data yang ingin disimpan sebelum mengganti atau menghapus berkas data lokal.

## Anggota Kelompok

1. Fatania Hasya Zulkarnaen (@ftasyaz)
2. Lulu Al Maknun (@lulualmknn)
3. Muhammad Naufal Azzamy (@rafixx286)
4. Regina Ridaila Andhika (@rgnandhika)

## Informasi Proyek

- **Nama Proyek:** Lost & Found
- **Mata Kuliah:** Dasar-Dasar Pemrograman 1 (DDP1)
- **Fakultas:** Fakultas Ilmu Komputer, Universitas Indonesia
- **Tahun Akademik:** 2026/2027
- **Repository:** [ftasyaz/lost-n-found](https://github.com/ftasyaz/lost-n-found)

---

Dikembangkan sebagai proyek akhir mata kuliah Dasar-Dasar Pemrograman 1.
