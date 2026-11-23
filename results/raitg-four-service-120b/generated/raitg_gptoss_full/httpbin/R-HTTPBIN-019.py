from httpbin.core import app
import base64
client = app.test_client()
cred = base64.b64encode(b'user:passwd').decode()
r = client.get('/basic-auth/user/passwd', headers={'Authorization': f'Basic {cred}'})
assert r.status_code == 200
assert r.get_json() == {"authenticated": True, "user": "user"}

from httpbin.core import app
import base64
client = app.test_client()
cred = base64.b64encode(b'user:wrong').decode()
r = client.get('/basic-auth/user/passwd', headers={'Authorization': f'Basic {cred}'})
assert r.status_code == 401
assert r.headers.get('WWW-Authenticate') == 'Basic realm="Fake Realm"'

from httpbin.core import app
client = app.test_client()
r = client.get('/basic-auth/user/passwd')
assert r.status_code == 401
assert r.headers.get('WWW-Authenticate') == 'Basic realm="Fake Realm"'
