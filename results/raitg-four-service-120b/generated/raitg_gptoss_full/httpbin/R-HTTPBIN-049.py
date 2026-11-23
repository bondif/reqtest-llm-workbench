from httpbin.core import app
import base64
client = app.test_client()
user = "alice"
passwd = "wonderland"
cred = f"{user}:{passwd}".encode()
auth_header = {"Authorization": "Basic " + base64.b64encode(cred).decode()}
resp = client.get(f"/basic-auth/{user}/{passwd}", headers=auth_header)
assert resp.status_code == 200
assert resp.is_json
assert resp.get_json() == {"authenticated": True, "user": user}

from httpbin.core import app
client = app.test_client()
resp = client.get("/basic-auth/alice")
assert resp.status_code == 404

from httpbin.core import app
client = app.test_client()
resp = client.get("/basic-auth/alice/wonderland/")
assert resp.status_code == 404
