from httpbin.core import app
client = app.test_client()
r = client.get('/redirect-to?url=http://example.org/&status_code=302')
assert r.status_code == 302
assert r.headers.get('Location') == 'http://example.org/'

from httpbin.core import app
client = app.test_client()
r = client.get('/redirect-to?url=http://example.org/&status_code=999')
assert r.status_code == 400

from httpbin.core import app
client = app.test_client()
r = client.get('/redirect-to?url=http://example.org/&status_code=301')
assert r.status_code == 301
assert r.headers.get('Location') == 'http://example.org/'
