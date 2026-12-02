SISTEM INFORMASI INVENTARIS BARANG



&#x20;Identitas Mahasiswa



\- Nama: Dhea Sandrina Maharani

\- NIM: 2371020065

\- Kelas: 7D SISTEM INFORMASI



&#x20;Deskripsi Proyek



Sistem Informasi Inventaris Barang merupakan aplikasi berbasis web yang dibuat menggunakan Python Flask dan database SQLite. Aplikasi ini digunakan untuk membantu pengelolaan data barang, pencatatan barang masuk dan keluar, serta pemantauan stok barang.



&#x20;Teknologi yang Digunakan



\- Python

\- Flask

\- SQLite

\- HTML dan CSS

\- JavaScript

\- RESTful API

\- Docker

\- Git dan GitHub



&#x20;Fitur Aplikasi



1\. Login admin.

2\. Dashboard informasi inventaris.

3\. Pengelolaan data barang.

4\. Pencatatan barang masuk.

5\. Pencatatan barang keluar.

6\. Riwayat transaksi.

7\. Manajemen pengguna.

8\. Laporan inventaris dalam bentuk PDF.

9\. REST API untuk pengelolaan data barang.



&#x20;Struktur Proyek



```text

Sistem Inventaris/

├── app/

│   ├── \_\_init\_\_.py

│   ├── models.py

│   ├── routes.py

│   ├── static/

│   └── templates/

├── .dockerignore

├── .gitignore

├── Dockerfile

├── buat\_admin.py

├── requirements.txt

└── run.py

```



&#x20;Menjalankan Aplikasi Secara Lokal



Aktifkan virtual environment:



```bash

venv\\Scripts\\activate

```



Install kebutuhan aplikasi:



```bash

pip install -r requirements.txt

```



Jalankan aplikasi:



```bash

python run.py

```



Buka browser:



```text

http://127.0.0.1:5000

```



&#x20;Menjalankan Aplikasi Menggunakan Docker



Build image:



```bash

docker build -t sistem-inventaris .

```



Jalankan container:



```bash

docker run -d -p 5001:5000 --name inventaris-container sistem-inventaris

```



Buka aplikasi:



```text

http://localhost:5001

```



&#x20;Repository GitHub



https://github.com/dsandrinamaharani-ship-it/sistem-inventaris-barang



&#x20;Video Tutorial dan Demonstrasi



\[Masukkan link Google Drive setelah video selesai dibuat]



&#x20;Arsitektur Aplikasi



Aplikasi Sistem Inventaris Barang menggunakan arsitektur Client-Server.



1\. Client: Pengguna mengakses aplikasi melalui browser.

2\. Server: Flask menerima dan memproses permintaan dari pengguna.

3\. Database: SQLite digunakan untuk menyimpan data barang, pengguna, dan transaksi.



Alur kerja aplikasi:



Browser → Flask (Routes) → Models → Database SQLite

## Dokumentasi REST API

Aplikasi ini menyediakan REST API untuk mengelola data inventaris barang menggunakan format JSON.

| Method | Endpoint | Fungsi |
|--------|----------|--------|
| GET | `/api/barang` | Menampilkan seluruh data barang |
| POST | `/api/barang` | Menambahkan data barang baru |
| PUT | `/api/barang/<id>` | Mengubah data barang berdasarkan ID |
| DELETE | `/api/barang/<id>` | Menghapus data barang berdasarkan ID |
| POST | `/api/transaksi` | Menambahkan transaksi barang masuk atau keluar |

### Format Komunikasi

REST API menggunakan format JSON untuk menerima dan mengirimkan data.

### Error Handling

Aplikasi menerapkan penanganan kesalahan menggunakan `try-except` agar kesalahan saat proses API dapat ditangani.

Kode status HTTP yang digunakan:

- `200 OK` : Permintaan berhasil.
- `201 Created` : Data berhasil ditambahkan.
- `400 Bad Request` : Data atau permintaan tidak valid.
- `404 Not Found` : Data tidak ditemukan.
- `500 Internal Server Error` : Terjadi kesalahan pada server.

Untuk REST API, aplikasi menerima permintaan HTTP menggunakan metode GET, POST, PUT, dan DELETE. Data dikirim dan diterima menggunakan format JSON.





