from httpbin.core import app
client = app.test_client()
r = client.delete('/delete')
assert r.status_code == 200
assert r.get_json()['method'] == 'DELETE'

from httpbin.core import app
client = app.test_client()
r = client.get('/delete')
assert r.status_code == 405

from httpbin.core import app
client = app.test_client()
r = client.open('/delete', method='delete')
assert r.status_code == 405
