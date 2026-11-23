from httpbin.core import app
client = app.test_client()
resp = client.delete('/delete')
assert resp.status_code == 200
payload = resp.get_json()
assert isinstance(payload, dict)
assert payload["url"] == "http://localhost/delete"
assert payload["args"] == {}
assert payload["data"] == ""
assert payload["json"] is None

from httpbin.core import app
client = app.test_client()
resp = client.get('/delete')
assert resp.status_code == 405

from httpbin.core import app
client = app.test_client()
resp = client.head('/delete')
assert resp.status_code == 405
