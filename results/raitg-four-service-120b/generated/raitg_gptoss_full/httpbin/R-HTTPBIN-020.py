from httpbin.core import app
import base64
client = app.test_client()
user = "user"
passwd = "passwd"
cred = base64.b64encode(f"{user}:{passwd}".encode()).decode()
resp = client.get(f"/basic-auth/{user}/{passwd}", headers={"Authorization": f"Basic {cred}"})
assert resp.status_code == 200
assert resp.is_json
assert resp.get_json() == {"authenticated": True, "user": user}

from httpbin.core import app
client = app.test_client()
user = "user"
passwd = "passwd"
resp = client.get(f"/basic-auth/{user}/{passwd}")
assert resp.status_code == 401
assert "WWW-Authenticate" in resp.headers
assert resp.headers["WWW-Authenticate"] == 'Basic realm="Fake Realm"'

from httpbin.core import app
client = app.test_client()
user = "user"
passwd = "passwd"
resp = client.get(f"/basic-auth/{user}/{passwd}", headers={"Authorization": "Basic "})
assert resp.status_code == 401
assert "WWW-Authenticate" in resp.headers
assert resp.headers["WWW-Authenticate"] == 'Basic realm="Fake Realm"'
