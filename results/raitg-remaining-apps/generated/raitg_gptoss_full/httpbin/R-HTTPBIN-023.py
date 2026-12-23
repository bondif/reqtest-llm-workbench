from httpbin.core import app
client = app.test_client()
r = client.get('/redirect/1')
assert r.status_code == 302
assert r.headers['Location'] == '/get'

from httpbin.core import app
client = app.test_client()
r = client.get('/redirect/-1')
assert r.status_code == 400

from httpbin.core import app
client = app.test_client()
r = client.get('/redirect/0')
assert r.status_code == 400
