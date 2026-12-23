from httpbin.core import app
client = app.test_client()
r = client.get('/status/200,301,404')
assert r.status_code in (200,301,404), f"Unexpected status {r.status_code}"

from httpbin.core import app
client = app.test_client()
r = client.get('/status/abc')
assert r.status_code == 400, f"Expected 400, got {r.status_code}"

from httpbin.core import app
client = app.test_client()
r = client.get('/status/100,599')
assert r.status_code in (100,599), f"Unexpected status {r.status_code}"
