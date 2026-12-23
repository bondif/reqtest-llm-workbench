from httpbin.core import app
client = app.test_client()
r = client.get('/redirect/1?absolute=true', follow_redirects=False)
assert r.status_code == 302
location = r.headers['Location']
assert location == 'http://localhost/get'

from httpbin.core import app
client = app.test_client()
r = client.get('/redirect/0', follow_redirects=False)
assert r.status_code == 500

from httpbin.core import app
client = app.test_client()
r = client.get('/redirect/2', follow_redirects=False)
assert r.status_code == 302
location = r.headers['Location']
assert location == '/redirect/1'
