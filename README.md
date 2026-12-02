# Lost & Found

**Temukan kembali barang yang hilang, bantu barang temuan pulang.**

Lost & Found adalah platform berbasis web yang dirancang untuk membantu pengguna melaporkan, mencari, dan menemukan barang yang hilang maupun barang yang ditemukan.

## Tentang Proyek

Kehilangan barang merupakan masalah yang dapat terjadi di mana saja. Namun, informasi mengenai barang hilang atau barang temuan sering kali tersebar dan sulit ditemukan oleh orang yang tepat.

Lost & Found hadir sebagai platform terpusat yang memungkinkan pengguna membagikan informasi mengenai barang hilang dan temuan. Dengan adanya platform ini, proses pencarian dan pengembalian barang diharapkan menjadi lebih mudah dan terorganisir.

Proyek ini dikembangkan sebagai bagian dari tugas akhir mata kuliah **Dasar-Dasar Pemrograman 1 (DDP1), Fakultas Ilmu Komputer, Universitas Indonesia**.

## Fitur Utama

Berikut merupakan fitur-fitur yang dirancang dalam aplikasi Lost & Found:

- **Login & Register** — Akun disimpan di SQLite, email harus unik, dan password disimpan sebagai hash.
- **Lost Items** — Menampilkan daftar barang yang dilaporkan hilang.
- **Found Items** — Menampilkan daftar barang yang ditemukan.
- **Item Submission** — Memungkinkan pengguna mengirimkan laporan barang hilang maupun barang temuan.
- **Search & Filtering** — Membantu pengguna mencari barang berdasarkan informasi atau kategori tertentu.
- **User Profile** — Menampilkan informasi akun dan laporan barang yang dibuat pengguna.
- **Item Detail** — Menampilkan informasi lengkap mengenai barang yang dilaporkan.
- **WhatsApp Contact** — Memudahkan pengguna menghubungi pelapor atau penemu barang.
- **Claim & Resolve Status** — Klaim barang temuan dan status pengembalian tersimpan di SQLite.

## Teknologi yang Digunakan

| Teknologi | Kegunaan |
|---|---|
| Python | Bahasa pemrograman utama |
| Flask | Framework untuk pengembangan web |
| HTML | Menyusun struktur halaman web |
| CSS | Mengatur tampilan dan desain halaman |
| JavaScript | Menambahkan interaktivitas pada halaman |
| SQLite | Menyimpan data aplikasi |
| Git & GitHub | Version control dan kolaborasi tim |

## Struktur Proyek

```text
lost-n-found/
├── static/              # File CSS, JavaScript, dan gambar
├── templates/           # Template halaman HTML
├── app.py               # Entry point aplikasi Flask
├── auth.py              # Proses autentikasi pengguna
├── found_page.py        # Halaman barang temuan
├── home_page.py         # Halaman utama
├── search_page.py       # Halaman pencarian barang
├── submission.py        # Proses pengiriman laporan
├── run_submission.py    # Menjalankan fitur submission
├── template.py          # Modul template
├── lost_found.db        # Database aplikasi
├── requirements.txt     # Daftar dependensi Python
└── README.md            # Dokumentasi proyek
```

## Instalasi dan Menjalankan Aplikasi

Data akun, barang hilang, dan barang temuan disimpan di `lost_found.db`. Akun perlu login untuk mengirim laporan; daftar barang dan halaman pencarian dapat dilihat tanpa login. Foto laporan menerima JPG, JPEG, PNG, atau WEBP hingga 5 MB.

### 1. Clone Repository

```bash
git clone https://github.com/ftasyaz/lost-n-found.git
```

### 2. Masuk ke Direktori Proyek

```bash
cd lost-n-found
```

### 3. Buat Virtual Environment

```bash
python -m venv .venv
```

Aktifkan virtual environment:

**Windows:**
```bash
.venv\Scripts\activate
```

**macOS/Linux:**
```bash
source .venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Jalankan Aplikasi

```bash
python app.py
```

Untuk menjaga sesi login tetap berlaku setelah aplikasi dimulai ulang, atur `SECRET_KEY` dengan nilai acak milikmu sebelum menjalankan aplikasi. Jika tidak diatur, aplikasi membuat kunci sementara saat mulai.

**PowerShell:**
```powershell
$env:SECRET_KEY = "ganti-dengan-kunci-acak-yang-panjang"
python app.py
```

### 6. Buka Aplikasi

Buka browser dan kunjungi:

```text
http://127.0.0.1:5000/
```

## Anggota Kelompok
1. Fatania Hasya Zulkarnaen (@ftasyaz) 2606859181
2. Lulu Al Maknun (@lulualmknn) 2606748553
3. Muhammad Naufal Azzamy (@rafixx286) 2606806686
4. Regina Ridaila Andhika (@rgnandhika) 2606806862



## Informasi Proyek

- **Nama Proyek:** Lost & Found
- **Mata Kuliah:** Dasar-Dasar Pemrograman 1 (DDP1)
- **Fakultas:** Fakultas Ilmu Komputer, Universitas Indonesia
- **Tahun Akademik:** 2026/2027
- **Repository:** [ftasyaz/lost-n-found](https://github.com/ftasyaz/lost-n-found)

---

Dikembangkan sebagai proyek akhir mata kuliah Dasar-Dasar Pemrograman 1.
