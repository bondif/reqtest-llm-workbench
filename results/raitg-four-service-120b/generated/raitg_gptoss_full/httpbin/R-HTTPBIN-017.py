from httpbin.core import app
client = app.test_client()
methods = ["GET","POST","PUT","PATCH","DELETE","HEAD","OPTIONS","TRACE"]
for m in methods:
    resp = client.open(path="/status/200", method=m)
    assert resp.status_code == 200, f"{m} returned {resp.status_code}"
    if m in ("HEAD", "OPTIONS"):
        assert resp.get_data() == b"", f"{m} body not empty"

from httpbin.core import app
client = app.test_client()
resp = client.get('/status/abc')
assert resp.status_code == 400, f"got {resp.status_code}"
assert b'Invalid status code' in resp.data, 'error message missing'

from httpbin.core import app
client = app.test_client()
resp = client.get('/status/100')
assert resp.status_code == 100, f"expected 100 got {resp.status_code}"
assert resp.get_data() == b"", 'body not empty for 100 status'
