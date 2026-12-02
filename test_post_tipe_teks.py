
import urllib.request
import urllib.error
import json

data = {
    'kode_barang': 'BRG007',
    'nama_barang': 12345,
    'kategori': 'Elektronik',
    'jumlah': 10,
    'kondisi': 'Baik',
    'lokasi': 'Gudang'
}

req = urllib.request.Request(
    'http://127.0.0.1:5000/api/barang',
    data=json.dumps(data).encode(),
    headers={'Content-Type': 'application/json'},
    method='POST'
)

try:
    r = urllib.request.urlopen(req)
    print('HTTP Status:', r.status)
    print(r.read().decode())

except urllib.error.HTTPError as e:
    print('HTTP Status:', e.code)
    print(e.read().decode())
