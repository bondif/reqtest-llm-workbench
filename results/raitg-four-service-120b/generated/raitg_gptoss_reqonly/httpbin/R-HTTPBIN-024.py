from httpbin.core import app
client = app.test_client()
resp = client.get('/redirect-to?url=https://example.com')
assert resp.status_code == 302
assert resp.headers.get('Location') == 'https://example.com'

from httpbin.core import app
client = app.test_client()
resp = client.get('/redirect-to')
assert resp.status_code == 404
assert b'url' in resp.data

from httpbin.core import app
client = app.test_client()
resp = client.get('/redirect-to?url=a')
assert resp.status_code == 302
assert resp.headers.get('Location') == 'a'
