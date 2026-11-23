from httpbin.core import app
client = app.test_client()
resp = client.get('/redirect-to?url=http://example.com&status_code=301')
assert resp.status_code == 301
loc = resp.headers.get('Location')
assert loc == 'http://example.com' or loc == b'http://example.com'

from httpbin.core import app
client = app.test_client()
resp = client.get('/redirect-to?url=http://example.com&status_code=200')
assert resp.status_code == 302
loc = resp.headers.get('Location')
assert loc == 'http://example.com' or loc == b'http://example.com'

from httpbin.core import app
client = app.test_client()
resp = client.get('/redirect-to?url=http://example.com&status_code=308')
assert resp.status_code == 308
loc = resp.headers.get('Location')
assert loc == 'http://example.com' or loc == b'http://example.com'
