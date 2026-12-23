from httpbin.core import app
client = app.test_client()
# GET
r = client.get('/status/200')
assert r.status_code == 200
assert r.data == b''
# POST
r = client.post('/status/200')
assert r.status_code == 200
assert r.data == b''
# PUT
r = client.put('/status/200')
assert r.status_code == 200
assert r.data == b''
# PATCH
r = client.patch('/status/200')
assert r.status_code == 200
assert r.data == b''
# DELETE
r = client.delete('/status/200')
assert r.status_code == 200
assert r.data == b''
# HEAD
r = client.head('/status/200')
assert r.status_code == 200
assert r.data == b''
# OPTIONS
r = client.options('/status/200')
assert r.status_code == 200
assert r.data == b''
# TRACE
r = client.trace('/status/200')
assert r.status_code == 200

from httpbin.core import app
client = app.test_client()
r = client.get('/status/999')
assert r.status_code == 404
assert r.data == b''

from httpbin.core import app
client = app.test_client()
r = client.get('/status/100')
assert r.status_code == 100
assert r.data == b''
