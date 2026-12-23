from httpbin.core import app
client = app.test_client()
resp = client.get('/cookies/set/foo/bar')
assert resp.status_code == 302
assert 'Set-Cookie' in resp.headers
assert resp.headers['Set-Cookie'].startswith('foo=bar')
assert resp.headers['Location'] == '/cookies'

from httpbin.core import app
client = app.test_client()
resp = client.get('/cookies/set/foo')
assert resp.status_code == 404

from httpbin.core import app
client = app.test_client()
resp = client.get('/cookies/set/foo/')
assert resp.status_code == 302
assert 'Set-Cookie' in resp.headers
assert resp.headers['Set-Cookie'].startswith('foo=')
assert resp.headers['Location'] == '/cookies'
