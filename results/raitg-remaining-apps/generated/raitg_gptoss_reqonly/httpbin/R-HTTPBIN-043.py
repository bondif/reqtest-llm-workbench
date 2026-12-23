from httpbin.core import app
client = app.test_client()
body = b'Hello'
r = client.post('/post', data=body)
assert r.status_code == 200
assert r.headers['Content-Length'] == str(len(r.data))
assert r.get_json()['data'] == body.decode('utf-8')

from httpbin.core import app
client = app.test_client()
r = client.get('/nonexistent')
assert r.status_code == 404

from httpbin.core import app
client = app.test_client()
body = b''
r = client.post('/post', data=body)
assert r.status_code == 200
assert r.headers['Content-Length'] == str(len(r.data))
assert r.get_json()['data'] == ''
