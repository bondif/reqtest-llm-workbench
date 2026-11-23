from flaskr import create_app
import tempfile, os
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path, 'SECRET_KEY': 's3cr3t!'})
client = app.test_client()
# register user
r = client.post('/auth/register', data={'username': 'u', 'password': 'p'})
assert r.status_code == 302
# login user
r = client.post('/auth/login', data={'username': 'u', 'password': 'p'})
assert r.status_code == 302
cookie = r.headers.get('Set-Cookie')
assert cookie is not None
session_val = cookie.split('session=')[1].split(';')[0]
serializer = app.session_interface.get_signing_serializer(app)
payload = serializer.loads(session_val)
assert isinstance(payload, dict)
assert 'user_id' in payload

from flaskr import create_app
import tempfile, os, hashlib
from itsdangerous import URLSafeTimedSerializer, BadSignature
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path, 'SECRET_KEY': 'correct_key'})
client = app.test_client()
# register
r = client.post('/auth/register', data={'username': 'u2', 'password': 'p2'})
assert r.status_code == 302
# login
r = client.post('/auth/login', data={'username': 'u2', 'password': 'p2'})
assert r.status_code == 302
cookie = r.headers.get('Set-Cookie')
assert cookie is not None
session_val = cookie.split('session=')[1].split(';')[0]
# serializer with wrong key
bad_serializer = URLSafeTimedSerializer('bad_key', salt='cookie-session', signer_kwargs={'key_derivation': 'hmac', 'digest_method': hashlib.sha1})
try:
    bad_serializer.loads(session_val)
    assert False, 'BadSignature not raised'
except BadSignature:
    pass

from flaskr import create_app
import tempfile, os
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path, 'SECRET_KEY': 'x'})
client = app.test_client()
# register
r = client.post('/auth/register', data={'username': 'u3', 'password': 'p3'})
assert r.status_code == 302
# login
r = client.post('/auth/login', data={'username': 'u3', 'password': 'p3'})
assert r.status_code == 302
cookie = r.headers.get('Set-Cookie')
assert cookie is not None
session_val = cookie.split('session=')[1].split(';')[0]
serializer = app.session_interface.get_signing_serializer(app)
payload = serializer.loads(session_val)
assert isinstance(payload, dict)
assert 'user_id' in payload
