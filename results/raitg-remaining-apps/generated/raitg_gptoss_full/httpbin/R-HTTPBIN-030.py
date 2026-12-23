from httpbin.core import app
client = app.test_client()
r = client.get('/cookies/set/foo/bar')
assert r.status_code == 302
assert 'Set-Cookie' in r.headers
assert r.headers['Set-Cookie'].startswith('foo=bar')
assert r.headers['Location'].endswith('/cookies')

from httpbin.core import app
client = app.test_client()
r = client.post('/cookies/set/foo/bar')
assert r.status_code == 405

from httpbin.core import app
client = app.test_client()
r = client.get('/cookies/set/foo/bar', follow_redirects=True)
assert r.status_code == 200
data = r.get_json()
assert data['cookies']['foo'] == 'bar'
