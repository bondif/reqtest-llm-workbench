from httpbin.core import app
client = app.test_client()
r = client.delete('/delete')
assert r.status_code == 200
data = r.get_json()
assert data['url'] == 'http://localhost/delete'
assert data['args'] == {}
assert data['headers']['Host'] == 'localhost'
assert data['form'] == {}
assert data['data'] == ''
assert data['files'] == {}
assert data['json'] is None
assert data['origin'] == '127.0.0.1'

from httpbin.core import app
client = app.test_client()
r = client.post('/delete')
assert r.status_code == 405

from httpbin.core import app
client = app.test_client()
r = client.delete('/delete?param=value')
assert r.status_code == 200
data = r.get_json()
assert data['url'] == 'http://localhost/delete?param=value'
assert data['args'] == {'param': 'value'}
