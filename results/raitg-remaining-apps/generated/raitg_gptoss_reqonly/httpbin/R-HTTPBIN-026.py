from httpbin.core import app
client = app.test_client()
r = client.get('/redirect-to?url=https://example.com&status_code=302')
assert r.status_code == 302
assert r.headers['Location'] == 'https://example.com'

from httpbin.core import app
client = app.test_client()
r = client.get('/redirect-to?url=https://example.com&status_code=200')
assert r.status_code == 400

from httpbin.core import app
client = app.test_client()
r = client.get('/redirect-to?url=https://example.com&status_code=299')
assert r.status_code == 400
