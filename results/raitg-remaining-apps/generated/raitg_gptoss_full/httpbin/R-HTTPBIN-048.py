from httpbin.core import app
client = app.test_client()
r = client.get('/redirect/15')
assert r.status_code == 302
assert r.headers['Location'] == '/redirect/14'

from httpbin.core import app
client = app.test_client()
r = client.get('/redirect/31')
assert r.status_code == 400

from httpbin.core import app
client = app.test_client()
r = client.get('/redirect/30')
assert r.status_code == 302
assert r.headers['Location'] == '/redirect/29'
