from httpbin.core import app
client = app.test_client()
r = client.get('/basic-auth/user/passwd', auth=('user','passwd'))
assert r.status_code == 200
assert r.get_json() == {"authenticated": True, "user": "user"}

from httpbin.core import app
client = app.test_client()
r = client.get('/basic-auth/user/')
assert r.status_code == 404

from httpbin.core import app
client = app.test_client()
r = client.get('/basic-auth/u/p', auth=('u','p'))
assert r.status_code == 200
assert r.get_json() == {"authenticated": True, "user": "u"}
