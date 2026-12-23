from httpbin.core import app
client = app.test_client()
r = client.get('/get')
assert r.status_code == 200

from httpbin.core import app
client = app.test_client()
r = client.get('/unknown_route')
assert r.status_code == 404

from httpbin.core import app
client = app.test_client()
r = client.get('/get/')
assert r.status_code == 404
