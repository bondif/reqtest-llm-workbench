from httpbin.core import app
client = app.test_client()
r = client.get('/get')
assert r.status_code == 200
j = r.get_json()
assert isinstance(j, dict)
assert set(j.keys()) == {'url', 'args', 'headers', 'origin'}

from httpbin.core import app
client = app.test_client()
r = client.post('/get')
assert r.status_code == 405

from httpbin.core import app
client = app.test_client()
r = client.head('/get')
assert r.status_code == 405
assert r.data == b''
