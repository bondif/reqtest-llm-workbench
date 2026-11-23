from httpbin.core import app
client = app.test_client()
resp = client.patch("/patch")
assert resp.status_code == 200
payload = resp.get_json()
assert isinstance(payload, dict)
assert payload.get("method") == "PATCH"

from httpbin.core import app
client = app.test_client()
resp = client.get("/patch")
assert resp.status_code == 405
assert resp.get_data() == b""

from httpbin.core import app
client = app.test_client()
resp = client.head("/patch")
assert resp.status_code == 405
assert resp.get_data() == b""
