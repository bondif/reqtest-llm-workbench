from httpbin.core import app
client = app.test_client()
r = client.get('/redirect/5', follow_redirects=False)
assert r.status_code == 302
assert r.headers.get('Location', '').endswith('/get')

from httpbin.core import app
client = app.test_client()
r = client.get('/redirect/30', follow_redirects=False)
assert r.status_code == 302
assert 'Location' in r.headers

from httpbin.core import app
client = app.test_client()
r = client.get('/redirect/0', follow_redirects=False)
assert r.status_code == 500
