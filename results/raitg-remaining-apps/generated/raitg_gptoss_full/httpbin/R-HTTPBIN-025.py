from httpbin.core import app
client = app.test_client()
url = "http://example.com"
r = client.get(f"/redirect-to?url={url}&status_code=307")
assert r.status_code == 307
assert r.headers["Location"] == url

from httpbin.core import app
client = app.test_client()
url = "http://example.com"
r = client.get(f"/redirect-to?url={url}&status_code=400")
assert r.status_code == 302
assert r.headers["Location"] == url

from httpbin.core import app
client = app.test_client()
url = "http://example.com"
r = client.get(f"/redirect-to?url={url}&status_code=308")
assert r.status_code == 308
assert r.headers["Location"] == url
r = client.get(f"/redirect-to?url={url}&status_code=309")
assert r.status_code == 302
assert r.headers["Location"] == url
