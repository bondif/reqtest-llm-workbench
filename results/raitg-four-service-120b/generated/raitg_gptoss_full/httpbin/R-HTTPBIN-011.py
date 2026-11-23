from httpbin.core import app
client = app.test_client()
resp = client.delete('/delete')
assert resp.status_code == 200
json_body = resp.get_json()
assert json_body['method'] == 'DELETE'

from httpbin.core import app
client = app.test_client()
resp = client.get('/delete')
assert resp.status_code == 405

from httpbin.core import app
client = app.test_client()
resp = client.put('/delete')
assert resp.status_code == 405
