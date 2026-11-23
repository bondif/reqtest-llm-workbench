from httpbin.core import app
client = app.test_client()
r = client.get('/get')
assert r.status_code == 200
ct = r.headers.get('Content-Type')
assert ct is not None
assert ct.split(';')[0] == 'application/json'
payload = r.get_json()
assert isinstance(payload, dict)
assert set(payload.keys()) >= {'url', 'args', 'headers', 'origin'}

from httpbin.core import app
client = app.test_client()
r = client.post('/get')
assert r.status_code == 405
ct = r.headers.get('Content-Type', '')
assert not ct.split(';')[0] == 'application/json'

from httpbin.core import app
client = app.test_client()
r = client.get('/get', headers={'Accept': 'text/html'})
assert r.status_code == 200
ct = r.headers.get('Content-Type')
assert ct.split(';')[0] == 'application/json'
