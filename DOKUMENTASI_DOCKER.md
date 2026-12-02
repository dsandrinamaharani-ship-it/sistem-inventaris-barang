&#x20;Dokumentasi Docker Sistem Inventaris Barang



&#x20;1. Deskripsi

Docker digunakan untuk membungkus aplikasi Sistem Inventaris Barang ke dalam container agar aplikasi dapat dijalankan dalam lingkungan yang terisolasi.



&#x20;2. Teknologi yang Digunakan

\- Python 3.11

\- Flask

\- SQLite

\- Docker



&#x20;3. Dockerfile

Aplikasi menggunakan Dockerfile untuk membangun image dengan tahapan:

1\. Menggunakan image dasar Python 3.11-slim.

2\. Menentukan direktori kerja `/app`.

3\. Menyalin requirements.txt.

4\. Menginstal seluruh dependensi aplikasi.

5\. Menyalin kode aplikasi ke dalam container.

6\. Membuka port 5000.

7\. Menjalankan aplikasi menggunakan run.py.



&#x20;4. Proses Build

Perintah untuk membangun Docker image:



```bash

docker build -t sistem-inventaris .

```



&#x20;5. Menjalankan Container

Perintah untuk menjalankan aplikasi:



```bash

docker run -d -p 5000:5000 --name inventaris sistem-inventaris

```



&#x20;6. Mengakses Aplikasi

Setelah container berjalan, aplikasi dapat diakses melalui browser:



http://localhost:5000



&#x20;7. Kesimpulan

Dengan menggunakan Docker, aplikasi Sistem Inventaris Barang dapat dijalankan melalui container sehingga lingkungan aplikasi dan dependensinya lebih mudah dikelola.

