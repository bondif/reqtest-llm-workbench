from httpbin.core import app
client = app.test_client()
r = client.get('/get?k=v&foo=bar')
assert r.status_code == 200
payload = r.get_json()
assert isinstance(payload, dict)
assert payload['args'] == {"k": "v", "foo": "bar"}

from httpbin.core import app
client = app.test_client()
r = client.post('/get')
assert r.status_code == 405

from httpbin.core import app
client = app.test_client()
r = client.get('/get')
assert r.status_code == 200
payload = r.get_json()
assert isinstance(payload, dict)
assert payload['args'] == {}
