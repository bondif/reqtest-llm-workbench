from httpbin.core import app
client = app.test_client()
resp = client.get('/get?foo=bar')
assert resp.status_code == 200
data = resp.get_json()
assert isinstance(data, dict)
assert set(data.keys()) == {'url', 'args', 'headers', 'origin'}
assert data['args'] == {'foo': 'bar'}
assert data['origin'] == '127.0.0.1'
assert data['url'].startswith('http://localhost/get')
assert data['url'].endswith('?foo=bar')
assert data['headers']['Host'] == 'localhost'

from httpbin.core import app
client = app.test_client()
resp = client.post('/get')
assert resp.status_code == 405

from httpbin.core import app
client = app.test_client()
resp = client.get('/get')
assert resp.status_code == 200
data = resp.get_json()
assert data['args'] == {}
assert data['url'].startswith('http://localhost/get')
assert data['origin'] == '127.0.0.1'
