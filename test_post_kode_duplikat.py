import urllib.request
import urllib.error
import json

url = 'http://127.0.0.1:5000/api/barang'

data = {
    'kode_barang': 'BRG001',
    'nama_barang': 'Barang Uji Duplikat',
    'kategori': 'Elektronik',
    'jumlah': 5,
    'kondisi': 'Baik',
    'lokasi': 'Gudang'
}

req = urllib.request.Request(
    url,
    data=json.dumps(data).encode(),
    headers={'Content-Type': 'application/json'},
    method='POST'
)

try:
    response = urllib.request.urlopen(req)
    print('HTTP Status:', response.status)
    print(response.read().decode())

except urllib.error.HTTPError as e:
    print('HTTP Status:', e.code)
    print(e.read().decode())