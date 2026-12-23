from httpbin.core import app
client = app.test_client()
r = client.get('/status/200')
assert r.status_code == 200

from httpbin.core import app
client = app.test_client()
r = client.get('/status/99')
assert r.status_code == 404

from httpbin.core import app
client = app.test_client()
r = client.get('/status/100')
assert r.status_code == 100
