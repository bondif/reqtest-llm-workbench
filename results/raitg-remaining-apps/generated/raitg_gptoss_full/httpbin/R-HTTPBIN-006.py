from httpbin.core import app
client = app.test_client()
payload = {"foo":"bar"}
r = client.put("/put", json=payload)
assert r.status_code == 200
resp = r.get_json()
assert resp["json"] == payload
assert resp["data"] == '{"foo":"bar"}'
assert resp["method"] == "PUT"
assert resp["url"].endswith("/put")
assert resp["origin"] == "127.0.0.1"
assert resp["args"] == {}
assert resp["form"] == {}
assert resp["files"] == {}
assert resp["headers"]["Content-Type"] == "application/json"

from httpbin.core import app
client = app.test_client()
r = client.get("/put")
assert r.status_code == 405
assert "PUT" in r.headers.get("Allow", "")

from httpbin.core import app
client = app.test_client()
invalid = b'{"foo":bar}'
r = client.put("/put", data=invalid, content_type="application/json")
assert r.status_code == 200
resp = r.get_json()
assert resp["json"] is None
assert resp["data"].startswith("data:")
