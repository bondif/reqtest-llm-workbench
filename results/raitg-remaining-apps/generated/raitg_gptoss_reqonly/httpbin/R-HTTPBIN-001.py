from httpbin.core import app
client = app.test_client()
r = client.get('/get')
assert r.status_code == 200
data = r.get_json()
assert data['url'] == 'http://localhost/get'
assert data['args'] == {}
assert data['headers']['Host'] == 'localhost'
assert data['origin'] == '127.0.0.1'

from httpbin.core import app
client = app.test_client()
r = client.post('/get')
assert r.status_code == 405

from httpbin.core import app
client = app.test_client()
r = client.get('/get?foo=')
assert r.status_code == 200
data = r.get_json()
assert data['url'] == 'http://localhost/get?foo='
assert data['args'] == {'foo': ''}
assert data['headers']['Host'] == 'localhost'
assert data['origin'] == '127.0.0.1'
