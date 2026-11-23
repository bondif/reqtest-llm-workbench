import json
from httpbin.core import app
client = app.test_client()
payload = {"alpha": "beta", "num": 42}
resp = client.put("/put", json=payload)
assert resp.status_code == 200
j = resp.get_json()
assert j["json"] == payload
assert j["data"] == json.dumps(payload, separators=(",", ":"))
assert j["args"] == {}
assert j["form"] == {}
assert j["files"] == {}
assert isinstance(j["url"], str) and j["url"].endswith("/put")
assert isinstance(j["origin"], str)

from httpbin.core import app
client = app.test_client()
resp = client.get("/put")
assert resp.status_code == 405


import base64, io, json
from httpbin.core import app
client = app.test_client()
file_content = b"hello world"
file_b64 = base64.b64encode(file_content).decode()
expected_file = f"data:application/octet-stream;base64,{file_b64}"
multipart = {
    "field": "value",
    "file": (io.BytesIO(file_content), "greeting.txt")
}
resp = client.put("/put?arg=val", data=multipart, content_type="multipart/form-data")
assert resp.status_code == 200
j = resp.get_json()
assert j["args"] == {"arg": "val"}
assert j["form"] == {"field": "value"}
assert j["files"]["file"] == expected_file
assert j["json"] is None
assert isinstance(j["url"], str) and j["url"].endswith("/put?arg=val")
