from httpbin.core import app
client = app.test_client()
resp = client.get('/headers', headers={'X-Secret-Env': 'secret', 'User-Agent': 'pytest'})
assert resp.status_code == 200
payload = resp.get_json()
assert isinstance(payload, dict)
assert 'headers' in payload
hdrs = payload['headers']
assert 'User-Agent' in hdrs and hdrs['User-Agent'] == 'pytest'
assert 'X-Secret-Env' not in hdrs

from httpbin.core import app
client = app.test_client()
resp = client.post('/headers')
assert resp.status_code == 405

from httpbin.core import app
client = app.test_client()
resp = client.get('/headers?show_env=1', headers={'X-Secret-Env': 'secret'})
assert resp.status_code == 200
payload = resp.get_json()
assert isinstance(payload, dict)
assert 'headers' in payload
hdrs = payload['headers']
assert 'X-Secret-Env' in hdrs and hdrs['X-Secret-Env'] == 'secret'
