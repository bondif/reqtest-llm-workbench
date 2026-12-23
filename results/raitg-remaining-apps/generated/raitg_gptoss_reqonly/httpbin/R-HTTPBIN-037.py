from httpbin.core import app
client = app.test_client()
r = client.get('/get', headers={'Accept': 'application/json'})
assert r.status_code == 200
assert r.headers['Content-Type'] == 'application/json'
data = r.get_json()
assert isinstance(data, dict)
assert data['url'] == 'http://localhost/get'

from httpbin.core import app
client = app.test_client()
r = client.get('/status/404', headers={'Accept': 'application/json'})
assert r.status_code == 404
assert r.data == b''

from httpbin.core import app
client = app.test_client()
r = client.get('/get', headers={'Accept': 'application/json; q=0.9'})
assert r.status_code == 200
assert r.headers['Content-Type'] == 'application/json'
data = r.get_json()
assert isinstance(data, dict)
assert data['url'] == 'http://localhost/get'
