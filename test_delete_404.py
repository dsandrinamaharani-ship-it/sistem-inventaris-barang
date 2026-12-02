
import urllib.request
import urllib.error

url = "http://127.0.0.1:5000/api/barang/999"

req = urllib.request.Request(
    url,
    method="DELETE"
)

try:
    response = urllib.request.urlopen(req)
    print("HTTP Status:", response.status)
    print(response.read().decode())

except urllib.error.HTTPError as e:
    print("HTTP Status:", e.code)
    print(e.read().decode())
