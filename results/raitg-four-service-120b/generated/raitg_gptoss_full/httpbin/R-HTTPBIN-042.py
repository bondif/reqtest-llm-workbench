from httpbin.core import app
client = app.test_client()
r = client.get('/redirect/1')
assert r.status_code == 302
assert r.headers['Location'] == '/get'

from httpbin.core import app
client = app.test_client()
r = client.get('/redirect/1?absolute=true')
assert r.status_code == 302
loc = r.headers['Location']
assert loc.startswith('http://') or loc.startswith('https://')
assert loc.endswith('/get')

from httpbin.core import app
client = app.test_client()
r = client.get('/redirect/0')
assert r.status_code == 500
