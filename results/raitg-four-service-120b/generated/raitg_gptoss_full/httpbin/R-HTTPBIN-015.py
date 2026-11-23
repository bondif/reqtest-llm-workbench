from httpbin.core import app
client = app.test_client()
resp = client.get('/status/200')
assert resp.status_code == 200

from httpbin.core import app
client = app.test_client()
resp = client.get('/status/abc')
assert resp.status_code == 400
assert b'Invalid status code' in resp.data

from httpbin.core import app
client = app.test_client()
resp = client.get('/status/99')
assert resp.status_code == 99
