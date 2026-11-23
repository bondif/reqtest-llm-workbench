from httpbin.core import app
client = app.test_client()
r = client.get('/get?a=1')
assert r.status_code == 200
cl = int(r.headers.get('Content-Length', -1))
assert cl == len(r.get_data())
assert b'"args":{"a":"1"}' in r.data

from httpbin.core import app
client = app.test_client()
r = client.post('/get')
assert r.status_code == 405
assert r.headers.get('Content-Type') != 'application/json'
cl = int(r.headers.get('Content-Length', -1))
assert cl == len(r.get_data())

from httpbin.core import app
client = app.test_client()
r = client.get('/get')
assert r.status_code == 200
cl = int(r.headers.get('Content-Length', -1))
assert cl == len(r.get_data())
assert b'"args":{}' in r.data
