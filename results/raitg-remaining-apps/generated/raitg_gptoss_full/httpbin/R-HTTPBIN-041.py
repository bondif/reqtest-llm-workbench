from httpbin.core import app
import base64
client = app.test_client()
# Positive test: encoded user and password
user_enc = "foo%20bar"
pass_enc = "p%40ssw%30rd"
user = "foo bar"
passwd = "p@ssw0rd"
auth_header = "Basic " + base64.b64encode(f"{user}:{passwd}".encode()).decode()
r = client.get(f"/basic-auth/{user_enc}/{pass_enc}", headers={"Authorization": auth_header})
assert r.status_code == 200
assert r.json == {"authenticated": True, "user": user}

from httpbin.core import app
import base64
client = app.test_client()
# Negative test: wrong password
user_enc = "foo%20bar"
pass_enc = "p%40ssw%30rd"
wrong_pass = "wrong"
# correct user
user = "foo bar"
passwd = wrong_pass
auth_header = "Basic " + base64.b64encode(f"{user}:{passwd}".encode()).decode()
r = client.get(f"/basic-auth/{user_enc}/{pass_enc}", headers={"Authorization": auth_header})
assert r.status_code == 401

from httpbin.core import app
import base64
client = app.test_client()
# Boundary test: percent sign
user_enc = "%25"
pass_enc = "%25"
user = "%"
passwd = "%"
auth_header = "Basic " + base64.b64encode(f"{user}:{passwd}".encode()).decode()
r = client.get(f"/basic-auth/{user_enc}/{pass_enc}", headers={"Authorization": auth_header})
assert r.status_code == 200
assert r.json == {"authenticated": True, "user": user}
