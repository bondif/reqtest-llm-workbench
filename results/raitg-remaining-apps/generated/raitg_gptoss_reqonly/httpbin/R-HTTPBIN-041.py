from httpbin.core import app
import base64
client = app.test_client()
user = "user name"
passwd = "pass/word"
encoded_user = "user%20name"
encoded_passwd = "pass%2Fword"
auth = base64.b64encode(f"{user}:{passwd}".encode()).decode()
r = client.get(f"/basic-auth/{encoded_user}/{encoded_passwd}", headers={"Authorization": f"Basic {auth}"})
assert r.status_code == 200
assert r.json() == {"authenticated": True, "user": user}

from httpbin.core import app
import base64
client = app.test_client()
user = "user name"
passwd = "pass/word"
wrong_passwd = "wrong"
encoded_user = "user%20name"
encoded_passwd = "pass%2Fword"
auth = base64.b64encode(f"{user}:{wrong_passwd}".encode()).decode()
r = client.get(f"/basic-auth/{encoded_user}/{encoded_passwd}", headers={"Authorization": f"Basic {auth}"})
assert r.status_code == 401

from httpbin.core import app
import base64
client = app.test_client()
user = "user/with/slash"
passwd = "pass"
encoded_user = "user%2Fwith%2Fslash"
encoded_passwd = "pass"
auth = base64.b64encode(f"{user}:{passwd}".encode()).decode()
r = client.get(f"/basic-auth/{encoded_user}/{encoded_passwd}", headers={"Authorization": f"Basic {auth}"})
assert r.status_code == 200
assert r.json() == {"authenticated": True, "user": user}
