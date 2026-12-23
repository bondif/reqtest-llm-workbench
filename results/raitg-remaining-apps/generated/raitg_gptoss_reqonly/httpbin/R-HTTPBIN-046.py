from httpbin.core import app
client = app.test_client()
r = client.post('/status/200')
assert r.status_code == 200
assert r.data == b''

from httpbin.core import app
client = app.test_client()
r = client.post('/status/abc')
assert r.status_code == 404

from httpbin.core import app
client = app.test_client()
r199 = client.post('/status/199')
assert r199.status_code == 199
assert r199.data == b''
r200 = client.post('/status/200')
assert r200.status_code == 200
assert r200.data == b''
r201 = client.post('/status/201')
assert r201.status_code == 201
assert r201.data == b''
