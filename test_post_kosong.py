
import urllib.request
import urllib.error

url = "http://127.0.0.1:5000/api/barang"

req = urllib.request.Request(
    url,
    data=b'{}',
    headers={"Content-Type": "application/json"},
    method="POST"
)

try:
    response = urllib.request.urlopen(req)
    print("HTTP Status:", response.status)
    print(response.read().decode())

except urllib.error.HTTPError as e:
    print("HTTP Status:", e.code)
    print(e.read().decode())
