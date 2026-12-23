from httpbin.core import app
client = app.test_client()
r = client.get('/redirect/2', follow_redirects=False)
assert r.status_code == 302
assert r.headers['Location'] == '/get'
r2 = client.get('/redirect/2', follow_redirects=True)
assert r2.status_code == 200

from httpbin.core import app
client = app.test_client()
r = client.get('/redirect/0')
assert r.status_code == 404

from httpbin.core import app
client = app.test_client()
r = client.get('/absolute-redirect/1', follow_redirects=False)
assert r.status_code == 302
assert r.headers['Location'].startswith('http://localhost')
r2 = client.get('/absolute-redirect/1', follow_redirects=True)
assert r2.status_code == 200
