from httpbin.core import app
import base64
client = app.test_client()
# Encode credentials for Basic Auth
auth_str = base64.b64encode(b'user:passwd').decode()
# Perform request with correct Authorization header
r = client.get('/basic-auth/user/passwd', headers={'Authorization': f'Basic {auth_str}'})
# Assertions
assert r.status_code == 200
assert r.json == {'authenticated': True, 'user': 'user'}
assert 'WWW-Authenticate' not in r.headers

from httpbin.core import app
client = app.test_client()
# Perform request without Authorization header
r = client.get('/basic-auth/user/passwd')
# Assertions
assert r.status_code == 401
assert r.headers['WWW-Authenticate'] == 'Basic realm="Fake Realm"'
assert r.data == b''

from httpbin.core import app
client = app.test_client()
# Perform request with empty Authorization header
r = client.get('/basic-auth/user/passwd', headers={'Authorization': 'Basic '})
# Assertions
assert r.status_code == 401
assert r.headers['WWW-Authenticate'] == 'Basic realm="Fake Realm"'
assert r.data == b''
