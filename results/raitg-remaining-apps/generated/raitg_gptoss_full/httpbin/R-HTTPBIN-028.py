from httpbin.core import app
client = app.test_client()
r = client.post('/redirect-to', data={'url': 'http://example.com', 'status_code': '302'})
assert r.status_code == 302
assert r.headers['Location'] == 'http://example.com'

from httpbin.core import app
client = app.test_client()
r = client.post('/redirect-to', data={})
assert r.status_code == 500

from httpbin.core import app
client = app.test_client()
r = client.post('/redirect-to', data={'url': 'http://example.com', 'status_code': '300'})
assert r.status_code == 300
assert r.headers['Location'] == 'http://example.com'
r = client.post('/redirect-to', data={'url': 'http://example.com', 'status_code': '399'})
assert r.status_code == 399
assert r.headers['Location'] == 'http://example.com'
