
import urllib.request
import urllib.error

url = 'http://127.0.0.1:5000/api/barang/tidak-ada'

try:
    response = urllib.request.urlopen(url)
    print("HTTP Status:", response.status)
    print(response.read().decode())

except urllib.error.HTTPError as e:
    print("HTTP Status:", e.code)
    print(e.read().decode())
