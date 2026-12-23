from httpbin.core import app
client = app.test_client()
r = client.patch('/patch')
assert r.status_code == 200

from httpbin.core import app
client = app.test_client()
r = client.get('/patch')
assert r.status_code == 405

from httpbin.core import app
client = app.test_client()
r = client.head('/patch')
assert r.status_code == 405
