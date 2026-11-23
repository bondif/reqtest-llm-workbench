from httpbin.core import app
app.testing = True
client = app.test_client()
resp = client.get('/get')
assert resp.status_code == 200
json_body = resp.get_json()
assert isinstance(json_body, dict)
assert set(json_body.keys()) >= {'url', 'args', 'headers', 'origin'}

from httpbin.core import app
app.testing = True
client = app.test_client()
resp = client.get('/nonexistent_route_xyz')
assert resp.status_code == 404

from httpbin.core import app
app.testing = True
client = app.test_client()
resp = client.get('/get/')
assert resp.status_code == 404
