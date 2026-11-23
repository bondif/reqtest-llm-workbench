from httpbin.core import app
client = app.test_client()
response = client.get('/headers', headers={'X-Custom-Header': 'TestValue'})
assert response.status_code == 200
payload = response.get_json()
assert isinstance(payload, dict)
assert 'headers' in payload
assert payload['headers'].get('X-Custom-Header') == 'TestValue'

from httpbin.core import app
client = app.test_client()
response = client.post('/headers')
assert response.status_code == 405

from httpbin.core import app
client = app.test_client()
response = client.get('/headers', headers={'X-Empty': ''})
assert response.status_code == 200
payload = response.get_json()
assert isinstance(payload, dict)
assert 'headers' in payload
assert payload['headers'].get('X-Empty') == ''
