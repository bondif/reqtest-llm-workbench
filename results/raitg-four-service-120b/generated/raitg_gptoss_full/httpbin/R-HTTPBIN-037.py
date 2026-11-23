from httpbin.core import app
client = app.test_client()
r = client.get('/get', headers={'Accept': 'application/json'})
assert r.status_code == 200
assert r.headers.get('Content-Type', '').startswith('application/json')
data = r.get_json()
assert isinstance(data, dict)
for key in ('url', 'args', 'headers', 'origin'):
    assert key in data

from httpbin.core import app
client = app.test_client()
r = client.get('/status/abc', headers={'Accept': 'application/json'})
assert r.status_code == 400
assert b'Invalid status code' in r.data

from httpbin.core import app
client = app.test_client()
r = client.get('/get', headers={'Accept': 'text/html, application/json'})
assert r.status_code == 200
assert r.headers.get('Content-Type', '').startswith('application/json')
