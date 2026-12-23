from httpbin.core import app
client = app.test_client()
r = client.get('/headers')
assert r.status_code == 200
data = r.get_json()
assert isinstance(data, dict)
assert 'headers' in data

from httpbin.core import app
client = app.test_client()
r = client.get('/unknown')
assert r.status_code == 404

from httpbin.core import app
client = app.test_client()
r = client.get('/headers/extra')
assert r.status_code == 404
