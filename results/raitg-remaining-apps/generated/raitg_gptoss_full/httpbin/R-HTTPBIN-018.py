from httpbin.core import app
client = app.test_client()
r = client.get('/basic-auth/user/passwd', auth=('user','passwd'))
assert r.status_code == 200
assert r.json() == {"authenticated": True, "user": "user"}

from httpbin.core import app
client = app.test_client()
r = client.get('/basic-auth/user/passwd', auth=('user','wrong'))
assert r.status_code == 401
assert r.headers.get('WWW-Authenticate') == 'Basic realm="Fake Realm"'
assert r.data == b''

from httpbin.core import app
client = app.test_client()
r = client.get('/basic-auth/user/pass%3Aword', auth=('user','pass:word'))
assert r.status_code == 200
assert r.json() == {"authenticated": True, "user": "user"}
