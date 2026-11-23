from app import app
client = app.test_client()
resp = client.get('/get?foo=bar')
assert resp.status_code == 200
data = resp.get_json()
assert isinstance(data, dict)
assert data['url'].endswith('/get?foo=bar')
assert data['args'] == {'foo': 'bar'}
assert 'Host' in data['headers']
assert data['origin'] == '127.0.0.1'

from app import app
client = app.test_client()
resp = client.post('/get')
assert resp.status_code == 405

from app import app
client = app.test_client()
resp = client.get('/get')
assert resp.status_code == 200
data = resp.get_json()
assert isinstance(data, dict)
assert data['args'] == {}
assert data['url'].endswith('/get')
assert data['origin'] == '127.0.0.1'
