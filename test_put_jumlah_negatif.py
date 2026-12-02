import urllib.request
import urllib.error
import json

data = {
    "kode_barang": "BRG003",
    "nama_barang": "Charger",
    "kategori": "Elektronik",
    "jumlah": -5,
    "kondisi": "Baik",
    "lokasi": "Ruang Administrasi"
}

req = urllib.request.Request(
    "http://127.0.0.1:5000/api/barang/3",
    data=json.dumps(data).encode(),
    headers={"Content-Type": "application/json"},
    method="PUT"
)

try:
    response = urllib.request.urlopen(req)
    print("HTTP Status:", response.status)
    print(response.read().decode())

except urllib.error.HTTPError as e:
    print("HTTP Status:", e.code)
    print(e.read().decode())