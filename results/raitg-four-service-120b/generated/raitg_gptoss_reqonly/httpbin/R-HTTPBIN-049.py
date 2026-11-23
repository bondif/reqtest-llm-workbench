from httpbin.core import app
client = app.test_client()
resp = client.get('/basic-auth/alice/secret')
assert resp.status_code == 200
payload = resp.get_json()
assert payload == {"authenticated": True, "user": "alice"}

from httpbin.core import app
client = app.test_client()
resp = client.get('/basic-auth/alice')
assert resp.status_code == 404

from httpbin.core import app
client = app.test_client()
resp = client.get('/basic-auth/a/b')
assert resp.status_code == 200
payload = resp.get_json()
assert payload == {"authenticated": True, "user": "a"}
