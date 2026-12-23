from httpbin.core import app
client = app.test_client()
r = client.get('/get')
assert r.status_code == 200
assert r.headers['Content-Type'] == 'application/json; charset=utf-8'
data = r.get_json()
assert isinstance(data, dict)
assert 'url' in data

from httpbin.core import app
client = app.test_client()
r = client.post('/get')
assert r.status_code == 405

from httpbin.core import app
client = app.test_client()
r = client.post('/post')
assert r.status_code == 200
assert r.headers['Content-Type'] == 'application/json; charset=utf-8'
data = r.get_json()
assert isinstance(data, dict)
assert data.get('method') == 'POST
