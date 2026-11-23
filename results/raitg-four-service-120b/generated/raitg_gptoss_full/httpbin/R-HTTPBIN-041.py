from httpbin.core import app
import base64, urllib.parse
client = app.test_client()

user_raw = "user@example.com"
passwd_raw = "p:/ss"
user_enc = urllib.parse.quote(user_raw, safe='')
passwd_enc = urllib.parse.quote(passwd_raw, safe='')
auth_val = base64.b64encode(f"{user_raw}:{passwd_raw}".encode()).decode()
headers = {"Authorization": f"Basic {auth_val}"}
resp = client.get(f"/basic-auth/{user_enc}/{passwd_enc}", headers=headers)
assert resp.status_code == 200
assert resp.is_json
assert resp.get_json() == {"authenticated": True, "user": user_raw}

from httpbin.core import app
import base64, urllib.parse
client = app.test_client()

user_raw = "user@example.com"
passwd_raw = "p:/ss"
user_enc = urllib.parse.quote(user_raw, safe='')
passwd_enc = urllib.parse.quote(passwd_raw, safe='')
# Wrong password supplied in header
auth_val = base64.b64encode(f"{user_raw}:wrongpass".encode()).decode()
headers = {"Authorization": f"Basic {auth_val}"}
resp = client.get(f"/basic-auth/{user_enc}/{passwd_enc}", headers=headers)
assert resp.status_code == 401
assert not resp.is_json or resp.get_json() is None

from httpbin.core import app
import base64, urllib.parse
client = app.test_client()

user_raw = "%user"
passwd_raw = "p%ss"
user_enc = urllib.parse.quote(user_raw, safe='')
passwd_enc = urllib.parse.quote(passwd_raw, safe='')
auth_val = base64.b64encode(f"{user_raw}:{passwd_raw}".encode()).decode()
headers = {"Authorization": f"Basic {auth_val}"}
resp = client.get(f"/basic-auth/{user_enc}/{passwd_enc}", headers=headers)
assert resp.status_code == 200
assert resp.is_json
assert resp.get_json() == {"authenticated": True, "user": user_raw}
