from httpbin.core import app
client = app.test_client()
resp = client.get('/headers?show_env=1', headers={'X-Forwarded-Proto': 'https'})
assert resp.status_code == 200
payload = resp.get_json()
assert isinstance(payload, dict)
assert 'headers' in payload
hdrs = payload['headers']
assert isinstance(hdrs, dict)
assert hdrs.get('X-Forwarded-Proto') == 'https'

from httpbin.core import app
client = app.test_client()
resp = client.get('/headers', headers={'X-Forwarded-Proto': 'https'})
assert resp.status_code == 200
payload = resp.get_json()
assert isinstance(payload, dict)
assert 'headers' in payload
hdrs = payload['headers']
assert isinstance(hdrs, dict)
assert hdrs.get('X-Forwarded-Proto') is None

from httpbin.core import app
client = app.test_client()
resp = client.get('/headers?show_env=', headers={'X-Forwarded-Proto': 'https', 'User-Agent': 'pytest'})
assert resp.status_code == 200
payload = resp.get_json()
assert isinstance(payload, dict)
assert 'headers' in payload
hdrs = payload['headers']
assert isinstance(hdrs, dict)
assert hdrs.get('X-Forwarded-Proto') == 'https'
assert hdrs.get('User-Agent') == 'pytest'
