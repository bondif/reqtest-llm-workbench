from httpbin.core import app
client = app.test_client()
r = client.get('/get?k=v')
assert r.status_code == 200
data = r.get_json()
assert data['args'] == {"k":"v"}

from httpbin.core import app
client = app.test_client()
r = client.post('/get')
assert r.status_code == 405

from httpbin.core import app
client = app.test_client()
r = client.get('/get?k=')
assert r.status_code == 200
data = r.get_json()
assert data['args'] == {"k":""}
