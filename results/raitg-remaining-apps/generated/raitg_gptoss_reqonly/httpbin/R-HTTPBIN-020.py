from httpbin.core import app
client = app.test_client()
import base64
auth = base64.b64encode(b'user:pass').decode()
r = client.get('/basic-auth/user/pass', headers={'Authorization': f'Basic {auth}'})
assert r.status_code == 200
data = r.get_json()
assert data == {"authenticated": True, "user": "user"}

from httpbin.core import app
client = app.test_client()
r = client.get('/basic-auth/user/pass')
assert r.status_code == 401

from httpbin.core import app
client = app.test_client()
r = client.get('/basic-auth/user/pass', headers={'Authorization': ''})
assert r.status_code == 401
