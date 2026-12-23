from httpbin.core import app
client = app.test_client()
r = client.get('/get?k=v')
assert r.status_code == 200
data = r.get_json()
assert 'args' in data
assert data['args'] == {'k': 'v'}

from httpbin.core import app
client = app.test_client()
r = client.get('/get')
assert r.status_code == 200
data = r.get_json()
assert 'args' in data
assert data['args'] == {}

from httpbin.core import app
client = app.test_client()
r = client.get('/get?k=v1&k=v2')
assert r.status_code == 200
data = r.get_json()
assert 'args' in data
assert data['args'] == {'k': ['v1', 'v2']
