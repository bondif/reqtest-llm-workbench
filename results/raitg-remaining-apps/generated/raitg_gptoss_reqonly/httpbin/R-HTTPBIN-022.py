from httpbin.core import app
client = app.test_client()
r = client.get('/redirect/1', follow_redirects=False)
assert r.status_code == 302
assert r.headers['Location'] == '/get'
r2 = client.get(r.headers['Location'])
assert r2.status_code == 200
assert r2.json['url'] == 'http://localhost/get'

from httpbin.core import app
client = app.test_client()
r = client.get('/redirect/2', follow_redirects=False)
assert r.status_code == 302
assert r.headers['Location'] == '/redirect/1'

from httpbin.core import app
client = app.test_client()
r = client.get('/redirect/1', follow_redirects=True)
assert r.status_code == 200
assert r.json['url'] == 'http://localhost/get'
