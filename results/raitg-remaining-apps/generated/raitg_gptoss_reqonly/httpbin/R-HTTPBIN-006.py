from httpbin.core import app
client = app.test_client()
r = client.put('/put', json={'key':'value'})
assert r.status_code == 200
data = r.json()
assert data['json'] == {'key':'value'}
assert data['data'] == r.get_data(as_text=True)
assert data['url'].endswith('/put')
assert data['origin'] != ''
assert data['headers']['Content-Type'] == 'application/json'
assert data['form'] == {}
assert data['files'] == {}
assert data['args'] == {}

from httpbin.core import app
client = app.test_client()
r = client.post('/put')
assert r.status_code == 405

from httpbin.core import app
client = app.test_client()
r = client.put('/put?x=1', data='a')
assert r.status_code == 200
data = r.json()
assert data['data'] == 'a'
assert data['args'] == {'x':'1'}
