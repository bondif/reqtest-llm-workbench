from httpbin.core import app
client = app.test_client()
r = client.get('/redirect-to', query_string={'url': 'https://example.com'})
assert r.status_code == 302
assert r.headers['Location'] == 'https://example.com'

from httpbin.core import app
client = app.test_client()
r = client.get('/redirect-to', query_string={'url': 'htp://bad'})
assert r.status_code == 400

from httpbin.core import app
client = app.test_client()
r = client.get('/redirect-to', query_string={'url': ''})
assert r.status_code == 400
