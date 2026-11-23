from httpbin.core import app
import base64

client = app.test_client()
cred = base64.b64encode(b"user:passwd").decode()
resp = client.get("/basic-auth/user/passwd", headers={"Authorization": f"Basic {cred}"})
assert resp.status_code == 200
assert resp.is_json
assert resp.get_json() == {"authenticated": True, "user": "user"}

from httpbin.core import app
import base64

client = app.test_client()
cred = base64.b64encode(b"user:wrong").decode()
resp = client.get("/basic-auth/user/passwd", headers={"Authorization": f"Basic {cred}"})
assert resp.status_code == 401
assert resp.headers.get("WWW-Authenticate") == 'Basic realm="Fake Realm"'

from httpbin.core import app

client = app.test_client()
resp = client.get("/basic-auth/user/passwd")
assert resp.status_code == 401
assert resp.headers.get("WWW-Authenticate") == 'Basic realm="Fake Realm"'
