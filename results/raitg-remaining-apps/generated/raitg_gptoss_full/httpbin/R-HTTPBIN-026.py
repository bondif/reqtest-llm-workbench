from httpbin.core import app
client = app.test_client()
resp = client.get('/redirect-to?url=http://example.com&status_code=302')
assert resp.status_code == 302
assert resp.headers['Location'] == 'http://example.com'

from httpbin.core import app
client = app.test_client()
resp = client.get('/redirect-to?url=http://example.com&status_code=200')
assert resp.status_code == 400

from httpbin.core import app
client = app.test_client()
resp = client.get('/redirect-to?url=http://example.com&status_code=300')
assert resp.status_code == 300
assert resp.headers['Location'] == 'http://example.com'
