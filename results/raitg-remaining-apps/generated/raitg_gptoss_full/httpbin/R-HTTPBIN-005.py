from httpbin.core import app
client = app.test_client()
r = client.post('/post', json={'foo':'bar'})
assert r.status_code == 200
data = r.get_json()
assert data['method'] == 'POST'
assert data['json'] == {'foo':'bar'}

from httpbin.core import app
client = app.test_client()
r = client.get('/post')
assert r.status_code == 405

from httpbin.core import app
client = app.test_client()
r = client.head('/post')
assert r.status_code == 405
