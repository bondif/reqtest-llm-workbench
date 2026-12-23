from httpbin.core import app
client = app.test_client()
r = client.post('/status/200')
assert r.status_code == 200
assert r.data == b''

from httpbin.core import app
client = app.test_client()
r = client.post('/status/404')
assert r.status_code == 404
assert r.data == b''

from httpbin.core import app
client = app.test_client()
r = client.post('/status/100')
assert r.status_code == 100
assert r.data == b''
