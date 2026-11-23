from httpbin.core import app
client = app.test_client()
custom = {"X-Custom-Header": "TestValue"}
resp = client.get("/headers", headers=custom)
assert resp.status_code == 200
payload = resp.get_json()
assert isinstance(payload, dict)
assert "headers" in payload
assert payload["headers"].get("X-Custom-Header") == "TestValue"

from httpbin.core import app
client = app.test_client()
resp = client.post("/headers")
assert resp.status_code == 405

from httpbin.core import app
client = app.test_client()
long_val = "a" * 1024
hdr = {"X-Long-Header": long_val}
resp = client.get("/headers", headers=hdr)
assert resp.status_code == 200
payload = resp.get_json()
assert payload["headers"].get("X-Long-Header") == long_val
