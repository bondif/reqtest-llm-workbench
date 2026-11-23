from httpbin.core import app
client = app.test_client()
resp = client.get('/status/200')
assert resp.status_code == 200
assert resp.data == b''

from httpbin.core import app
client = app.test_client()
resp = client.get('/status/xyz')
assert resp.status_code == 400

from httpbin.core import app
client = app.test_client()
resp = client.get('/status/199')
assert resp.status_code == 199
assert resp.data == b''
