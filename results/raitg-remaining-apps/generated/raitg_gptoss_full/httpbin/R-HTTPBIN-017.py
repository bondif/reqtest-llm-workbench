from httpbin.core import app
client = app.test_client()
methods = ['GET','POST','PUT','DELETE','PATCH','TRACE','HEAD']
for m in methods:
    r = client.open('/status/200', method=m)
    assert r.status_code == 200
    assert r.data == b''
r = client.open('/status/302', method='GET')
assert r.status_code == 302
assert r.headers['Location'] == '/redirect/1'
assert r.data == b''

from httpbin.core import app
client = app.test_client()
r = client.get('/status/abc')
assert r.status_code == 400
assert b'Invalid status code' in r.data

from httpbin.core import app
client = app.test_client()
r = client.open('/status/200', method='HEAD')
assert r.status_code == 200
assert r.data == b''
r = client.open('/status/200', method='TRACE')
assert r.status_code == 200
assert r.data == b''
