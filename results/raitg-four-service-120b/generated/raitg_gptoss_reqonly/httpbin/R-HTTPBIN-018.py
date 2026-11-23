from httpbin.core import app
import base64

client = app.test_client()
user = "alice"
passwd = "wonderland"
auth = "Basic " + base64.b64encode(f"{user}:{passwd}".encode()).decode()
resp = client.get(f"/basic-auth/{user}/{passwd}", headers={"Authorization": auth})
assert resp.status_code == 200
assert resp.get_json() == {"authenticated": True, "user": user}

from httpbin.core import app
import base64

client = app.test_client()
user = "bob"
passwd = "secret"
wrong = "wrong"
auth = "Basic " + base64.b64encode(f"{user}:{wrong}".encode()).decode()
resp = client.get(f"/basic-auth/{user}/{passwd}", headers={"Authorization": auth})
assert resp.status_code == 401
assert resp.get_json() == {"authenticated": False, "user": user}

from httpbin.core import app
import base64

client = app.test_client()
user = "x"
passwd = "y"
auth = "Basic " + base64.b64encode(f"{user}:{passwd}".encode()).decode()
resp = client.get(f"/basic-auth/{user}/{passwd}", headers={"Authorization": auth})
assert resp.status_code == 200
assert resp.get_json() == {"authenticated": True, "user": user}
