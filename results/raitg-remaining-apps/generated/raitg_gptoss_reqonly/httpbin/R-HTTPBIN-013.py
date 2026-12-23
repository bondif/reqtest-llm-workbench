from httpbin.core import app
client = app.test_client()
r = client.get('/headers?show_env=1', headers={'X-My-Env': 'testvalue'})
assert r.status_code == 200
data = r.get_json()
assert 'X-My-Env' in data['headers']
assert data['headers']['X-My-Env'] == 'testvalue'
assert 'Host' in data['headers']

from httpbin.core import app
client = app.test_client()
r = client.get('/headers?show_env=0', headers={'X-My-Env': 'testvalue'})
assert r.status_code == 200
data = r.get_json()
assert 'X-My-Env' not in data['headers']
assert 'Host' in data['headers']

from httpbin.core import app
client = app.test_client()
r = client.get('/headers?show_env=2', headers={'X-My-Env': 'testvalue'})
assert r.status_code == 200
data = r.get_json()
assert 'X-My-Env' not in data['headers']
assert 'Host' in data['headers']
