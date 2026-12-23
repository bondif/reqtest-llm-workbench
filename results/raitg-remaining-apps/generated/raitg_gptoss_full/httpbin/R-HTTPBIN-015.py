from httpbin.core import app
client = app.test_client()
r = client.get('/status/200')
assert r.status_code == 200
assert r.data == b''

from httpbin.core import app
client = app.test_client()
r = client.get('/status/abc')
assert r.status_code == 400
assert r.data == b'Invalid status code'

from httpbin.core import app
client = app.test_client()
r = client.get('/status/200,abc')
assert r.status_code == 400
assert r.data == b'Invalid status code'
