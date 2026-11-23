from httpbin.core import app
client = app.test_client()
payload = {"foo": "bar", "num": 123}
resp = client.patch('/patch', json=payload)
assert resp.status_code == 200
data = resp.get_json()
assert data["url"] == "http://localhost/patch"
assert data["args"] == {}
assert isinstance(data["headers"], dict)
assert data["json"] == payload
assert data["form"] == {}
assert data["data"] == ""
assert data["files"] == {}
assert "origin" in data

from httpbin.core import app
client = app.test_client()
bad_json = b'{"foo":"bar"'  # missing closing brace
resp = client.patch('/patch', data=bad_json, content_type='application/json')
assert resp.status_code == 400

import json
from httpbin.core import app
client = app.test_client()
large_str = "x" * 1024
payload = {"large": large_str}
resp = client.patch('/patch', json=payload)
assert resp.status_code == 200
data = resp.get_json()
assert data["json"]["large"] == large_str
assert len(data["json"]["large"]) == 1024
expected = json.dumps(payload)
assert data["data"] == expected
