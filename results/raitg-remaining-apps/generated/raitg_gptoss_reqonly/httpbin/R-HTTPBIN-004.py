from httpbin.core import app
client = app.test_client()
payload = {"foo":"bar"}
r = client.post('/post', json=payload)
assert r.status_code == 200
resp = r.get_json()
assert resp["json"] == payload
assert resp["form"] == {}
assert resp["data"] == '{"foo":"bar"}'
assert resp["url"].endswith('/post')
assert isinstance(resp["origin"], str)
assert resp["args"] == {}
assert resp["files"] == {}

from httpbin.core import app
client = app.test_client()
r = client.delete('/post')
assert r.status_code == 405

from httpbin.core import app
client = app.test_client()
payload = {}
r = client.post('/post', json=payload)
assert r.status_code == 200
resp = r.get_json()
assert resp["json"] == payload
assert resp["form"] == {}
assert resp["data"] == '{}'
assert resp["url"].endswith('/post')
assert isinstance(resp["origin"], str)
assert resp["args"] == {}
assert resp["files"] == {}
