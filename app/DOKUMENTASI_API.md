 Dokumentasi REST API Sistem Inventaris Barang

 1. Deskripsi
REST API digunakan untuk mengelola data barang dan transaksi pada aplikasi Sistem Inventaris Barang. API menggunakan format JSON sebagai media pertukaran data.

 2. Endpoint API Barang

| Metode | Endpoint | Fungsi |
|---|---|---|
| GET | `/api/barang` | Menampilkan data barang |
| POST | `/api/barang` | Menambahkan data barang |
| PUT | `/api/barang` | Memperbarui data barang |
| DELETE | `/api/barang` | Menghapus data barang |

 3. Endpoint API Transaksi

| Metode | Endpoint | Fungsi |
|---|---|---|
| POST | `/api/transaksi` | Menambahkan transaksi barang masuk atau keluar |

 4. Format Data
API menggunakan format JSON untuk mengirim dan menerima data.

 5. Penanganan Kesalahan
API melakukan validasi input dan memberikan respons sesuai kondisi permintaan, antara lain:

- `200`: Permintaan berhasil.
- `201`: Data berhasil dibuat.
- `400`: Data yang dikirim tidak valid atau tidak lengkap.
- `404`: Data yang diminta tidak ditemukan.
- `500`: Terjadi kesalahan pada server.

 6. Validasi Data
Validasi dilakukan untuk memastikan data yang dikirim sesuai ketentuan, seperti pemeriksaan field wajib, tipe data, jumlah barang, dan kode barang duplikat.