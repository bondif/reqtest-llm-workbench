import base64
from httpbin.core import app
client = app.test_client()
user = "alice"
passwd = "wonderland"
cred = f"{user}:{passwd}"
auth = "Basic " + base64.b64encode(cred.encode()).decode()
resp = client.get(f"/basic-auth/{user}/{passwd}", headers={"Authorization": auth})
assert resp.status_code == 200
assert resp.is_json
assert resp.get_json() == {"authenticated": True, "user": user}

from httpbin.core import app
client = app.test_client()
user = "bob"
passwd = "builder"
resp = client.get(f"/basic-auth/{user}/{passwd}")
assert resp.status_code == 401
assert resp.is_json
assert resp.get_json() == {"authenticated": False, "user": None}

from httpbin.core import app
client = app.test_client()
user = "charlie"
passwd = "chocolate"
auth = "Basic "  # empty credentials after scheme
resp = client.get(f"/basic-auth/{user}/{passwd}", headers={"Authorization": auth})
assert resp.status_code == 401
assert resp.is_json
assert resp.get_json() == {"authenticated": False, "user": None}
