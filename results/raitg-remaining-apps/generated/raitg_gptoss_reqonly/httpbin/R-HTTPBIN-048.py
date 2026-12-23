from httpbin.core import app
client = app.test_client()
r = client.get('/redirect/5', follow_redirects=True)
assert r.status_code == 200
assert r.json()['url'] == 'http://localhost/get'

from httpbin.core import app
client = app.test_client()
r = client.get('/redirect/31', follow_redirects=True)
assert r.status_code == 404

from httpbin.core import app
client = app.test_client()
r = client.get('/redirect/30', follow_redirects=True)
assert r.status_code == 200
assert r.json()['url'] == 'http://localhost/get'
