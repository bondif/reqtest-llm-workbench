from httpbin.core import app
client = app.test_client()
r = client.put('/put')
assert r.status_code == 200

from httpbin.core import app
client = app.test_client()
r = client.get('/put')
assert r.status_code == 405

from httpbin.core import app
client = app.test_client()
r = client.open('/put', method='put')
assert r.status_code == 405
