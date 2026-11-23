from httpbin.core import app
import base64
client = app.test_client()
user = "testuser"
passwd = "testpass"
auth = base64.b64encode(f"{user}:{passwd}".encode()).decode()
resp = client.get(f"/basic-auth/{user}/{passwd}", headers={"Authorization": f"Basic {auth}"})
assert resp.status_code == 200
assert resp.get_json() == {"authenticated": True, "user": user}

from httpbin.core import app
import base64
client = app.test_client()
user = "testuser"
correct_pass = "testpass"
wrong_pass = "wrongpass"
auth = base64.b64encode(f"{user}:{wrong_pass}".encode()).decode()
resp = client.get(f"/basic-auth/{user}/{correct_pass}", headers={"Authorization": f"Basic {auth}"})
assert resp.status_code == 401
assert "WWW-Authenticate" in resp.headers
assert resp.headers["WWW-Authenticate"].startswith("Basic")

from httpbin.core import app
import base64
client = app.test_client()
user = "a"
passwd = "b"
auth = base64.b64encode(f"{user}:{passwd}".encode()).decode()
resp = client.get(f"/basic-auth/{user}/{passwd}", headers={"Authorization": f"Basic {auth}"})
assert resp.status_code == 200
assert resp.get_json() == {"authenticated": True, "user": user}
