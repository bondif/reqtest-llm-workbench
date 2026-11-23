import base64, urllib.parse
from httpbin.core import app
client = app.test_client()
user = "john doe"
passwd = "p@ss word"
enc_user = urllib.parse.quote(user, safe='')
enc_passwd = urllib.parse.quote(passwd, safe='')
url = f"/basic-auth/{enc_user}/{enc_passwd}"
auth = base64.b64encode(f"{user}:{passwd}".encode()).decode()
r = client.get(url, headers={"Authorization": f"Basic {auth}"})
assert r.status_code == 200
assert r.is_json
expected = {"authenticated": True, "user": user}
assert r.get_json() == expected

import base64, urllib.parse
from httpbin.core import app
client = app.test_client()
user = "john doe"
passwd = "p@ss word"
enc_user = urllib.parse.quote(user, safe='')
enc_passwd = urllib.parse.quote(passwd, safe='')
url = f"/basic-auth/{enc_user}/{enc_passwd}"
auth = base64.b64encode(f"{user}:wrong".encode()).decode()
r = client.get(url, headers={"Authorization": f"Basic {auth}"})
assert r.status_code == 401

import base64, urllib.parse
from httpbin.core import app
client = app.test_client()
user = "a/b"
passwd = "c/d"
enc_user = urllib.parse.quote(user, safe='')
enc_passwd = urllib.parse.quote(passwd, safe='')
url = f"/basic-auth/{enc_user}/{enc_passwd}"
auth = base64.b64encode(f"{user}:{passwd}".encode()).decode()
r = client.get(url, headers={"Authorization": f"Basic {auth}"})
assert r.status_code == 200
assert r.is_json
expected = {"authenticated": True, "user": user}
assert r.get_json() == expected
