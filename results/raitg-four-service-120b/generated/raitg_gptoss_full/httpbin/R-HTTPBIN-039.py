from httpbin.core import app
client = app.test_client()
headers = {
    "Origin": "http://example.com",
    "Access-Control-Request-Method": "GET",
    "Access-Control-Request-Headers": "X-Custom-Header",
}
resp = client.open("/get", method="OPTIONS", headers=headers)
assert resp.status_code == 200
assert "Access-Control-Allow-Methods" in resp.headers
methods = resp.headers["Access-Control-Allow-Methods"]
assert "GET" in [m.strip() for m in methods.split(",")]
assert "Access-Control-Allow-Headers" in resp.headers
allowed_headers = resp.headers["Access-Control-Allow-Headers"]
assert "X-Custom-Header" in [h.strip() for h in allowed_headers.split(",")]

from httpbin.core import app
client = app.test_client()
headers = {"Origin": "http://example.com", "Access-Control-Request-Method": "GET"}
resp = client.open("/nonexistent", method="OPTIONS", headers=headers)
assert resp.status_code == 404

from httpbin.core import app
client = app.test_client()
headers = {"Origin": "http://example.com", "Access-Control-Request-Method": "POST"}
resp = client.open("/post", method="OPTIONS", headers=headers)
assert resp.status_code == 200
assert "Access-Control-Allow-Methods" in resp.headers
methods_set = set(m.strip() for m in resp.headers["Access-Control-Allow-Methods"].split(","))
assert methods_set == {"POST", "OPTIONS"}
