from httpbin.core import app
client = app.test_client()
url = "http://example.com"
r = client.get(f"/redirect-to?url={url}")
assert r.status_code == 302
assert r.headers.get("Location") == url
import json
data = json.loads(r.data)
assert data == {"url": url}

from httpbin.core import app
client = app.test_client()
r = client.get("/redirect-to")
assert r.status_code == 400

from httpbin.core import app
client = app.test_client()
r = client.get("/redirect-to?url=")
assert r.status_code == 400
