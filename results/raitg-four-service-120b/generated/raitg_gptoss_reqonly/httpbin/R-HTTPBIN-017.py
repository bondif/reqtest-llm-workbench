from httpbin.core import app
client = app.test_client()
verbs = ["GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS", "TRACE"]
for v in verbs:
    resp = client.open(method=v, path="/status/200")
    assert resp.status_code == 200
    assert resp.get_data() == b""

from httpbin.core import app
client = app.test_client()
resp = client.open(method="CONNECT", path="/status/200")
assert resp.status_code == 405
assert resp.get_data() == b""

from httpbin.core import app
client = app.test_client()
for code in (100, 599):
    resp = client.get(f"/status/{code}")
    assert resp.status_code == code
    assert resp.get_data() == b""
