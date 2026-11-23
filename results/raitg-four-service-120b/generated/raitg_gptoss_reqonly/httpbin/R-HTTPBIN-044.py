from httpbin.core import app
client = app.test_client()
name_enc = "my%20cookie"
value_enc = "val%21%40"
resp = client.get(f"/cookies/set/{name_enc}/{value_enc}", follow_redirects=True)
assert resp.status_code == 200
payload = resp.get_json()
assert isinstance(payload, dict)
assert "cookies" in payload
assert payload["cookies"] == {"my cookie": "val!@"}

from httpbin.core import app
client = app.test_client()
bad_name = "bad%2"
value = "ok"
resp = client.get(f"/cookies/set/{bad_name}/{value}", follow_redirects=False)
assert resp.status_code == 400

from httpbin.core import app
client = app.test_client()
name_enc = "%7E"
value_enc = "%7F"
resp = client.get(f"/cookies/set/{name_enc}/{value_enc}", follow_redirects=True)
assert resp.status_code == 200
payload = resp.get_json()
assert payload["cookies"] == {"~": "\x7f"}
