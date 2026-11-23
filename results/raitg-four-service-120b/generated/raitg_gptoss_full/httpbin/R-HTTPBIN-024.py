from httpbin.core import app
client = app.test_client()
url = "http://example.com/redirect"
r = client.get(f"/redirect-to?url={url}")
assert r.status_code == 302
assert r.headers.get("Location") == url

from httpbin.core import app
client = app.test_client()
r = client.get("/redirect-to")
assert r.status_code == 500

from httpbin.core import app
client = app.test_client()
url = "http://example.com"
r = client.get(f"/redirect-to?url={url}&status_code=300")
assert r.status_code == 300
assert r.headers.get("Location") == url
