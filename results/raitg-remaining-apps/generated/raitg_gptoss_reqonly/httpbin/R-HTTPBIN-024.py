from httpbin.core import app
client = app.test_client()
url = "https://example.com"
r = client.get(f"/redirect-to?url={url}")
assert r.status_code == 302
assert r.headers['Location'] == url

from httpbin.core import app
client = app.test_client()
r = client.get("/redirect-to")
assert r.status_code == 400

from httpbin.core import app
client = app.test_client()
r = client.get("/redirect-to?url=")
assert r.status_code == 302
assert r.headers['Location'] == ""
