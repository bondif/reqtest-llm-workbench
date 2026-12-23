from httpbin.core import app
client = app.test_client()
r = client.get('/get')
assert r.status_code == 200
json_data = r.get_json()
assert json_data['method'] == 'GET'

from httpbin.core import app
client = app.test_client()
r = client.post('/get')
assert r.status_code == 405

from httpbin.core import app
client = app.test_client()
r = client.head('/get')
assert r.status_code == 405
