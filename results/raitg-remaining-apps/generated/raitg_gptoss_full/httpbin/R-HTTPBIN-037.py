from httpbin.core import app
client = app.test_client()
r = client.get('/get', headers={'Accept': 'application/json'})
assert r.status_code == 200
assert r.headers['Content-Type'] == 'application/json'
data = r.get_json()
assert isinstance(data, dict)
assert data['args'] == {}
assert data['method'] == 'GET'

from httpbin.core import app
client = app.test_client()
r = client.get('/status/200', headers={'Accept': 'application/json'})
assert r.status_code == 200
assert 'application/json' not in r.headers.get('Content-Type', '')

from httpbin.core import app
client = app.test_client()
r = client.get('/get', headers={'Accept': 'application/json, text/html;q=0.9'})
assert r.status_code == 200
assert r.headers['Content-Type'] == 'application/json'
data = r.get_json()
assert isinstance(data, dict)
assert data['args'] == {}
