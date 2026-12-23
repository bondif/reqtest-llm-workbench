import requests
url = "https://httpbin.org/basic-auth/user/passwd"
resp = requests.get(url, auth=("user", "passwd"))
assert resp.status_code == 200, f"Expected 200, got {resp.status_code}"
data = resp.json()
assert data.get("authenticated") is True, "Authenticated flag not true"
assert data.get("user") == "user", "User mismatch"

import requests
url = "https://httpbin.org/basic-auth/user/wrong"
resp = requests.get(url, auth=("user", "wrong"))
assert resp.status_code == 401, f"Expected 401, got {resp.status_code}"
assert resp.headers.get("WWW-Authenticate") == 'Basic realm="httpbin.org"', "Missing or wrong WWW-Authenticate header"

import requests
url = "https://httpbin.org/basic-auth/user/x"
resp = requests.get(url, auth=("user", "x"))
assert resp.status_code == 401, f"Expected 401, got {resp.status_code}"
assert resp.headers.get("WWW-Authenticate") == 'Basic realm="httpbin.org"', "Missing or wrong WWW-Authenticate header"
