from flaskr import create_app
import tempfile, os, json
from itsdangerous import Signer

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path, 'SECRET_KEY': 'mysecret'})
client = app.test_client()

# register user
r = client.post('/auth/register', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302

# login
r = client.post('/auth/login', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302

# get session cookie
cookie = next(c.value for c in client.cookie_jar if c.name == 'session')
assert cookie

# unsign cookie
signer = Signer(app.config['SECRET_KEY'], salt='cookie-session')
data = signer.unsign(cookie).decode()
session_data = json.loads(data)
assert 'user_id' in session_data

from flaskr import create_app
import tempfile, os
from itsdangerous import Signer, BadSignature

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path, 'SECRET_KEY': 'mysecret'})
client = app.test_client()

# register user
r = client.post('/auth/register', data={'username': 'bob', 'password': 'secret'})
assert r.status_code == 302

# login
r = client.post('/auth/login', data={'username': 'bob', 'password': 'secret'})
assert r.status_code == 302

# get session cookie
cookie = next(c.value for c in client.cookie_jar if c.name == 'session')
assert cookie

# tamper cookie
tampered = cookie + 'tamper'
signer = Signer(app.config['SECRET_KEY'], salt='cookie-session')
try:
    signer.unsign(tampered)
    assert False, "Unsigned tampered cookie should raise BadSignature"
except BadSignature:
    pass

from flaskr import create_app
import tempfile, os, json
from itsdangerous import Signer

# app with minimal secret key
fd1, path1 = tempfile.mkstemp(); os.close(fd1)
app1 = create_app({'TESTING': True, 'DATABASE': path1, 'SECRET_KEY': 'a'})
client1 = app1.test_client()

# register and login
r = client1.post('/auth/register', data={'username': 'charlie', 'password': 'secret'})
assert r.status_code == 302
r = client1.post('/auth/login', data={'username': 'charlie', 'password': 'secret'})
assert r.status_code == 302
cookie1 = next(c.value for c in client1.cookie_jar if c.name == 'session')
assert cookie1

# unsign with minimal key
signer1 = Signer(app1.config['SECRET_KEY'], salt='cookie-session')
data1 = signer1.unsign(cookie1).decode()
session1 = json.loads(data1)
assert 'user_id' in session1

# app with different secret key
fd2, path2 = tempfile.mkstemp(); os.close(fd2)
app2 = create_app({'TESTING': True, 'DATABASE': path2, 'SECRET_KEY': 'b'})
client2 = app2.test_client()

# register and login
r = client2.post('/auth/register', data={'username': 'charlie', 'password': 'secret'})
assert r.status_code == 302
r = client2.post('/auth/login', data={'username': 'charlie', 'password': 'secret'})
assert r.status_code == 302
cookie2 = next(c.value for c in client2.cookie_jar if c.name == 'session')
assert cookie2

# unsign with different key
signer2 = Signer(app2.config['SECRET_KEY'], salt='cookie-session')
data2 = signer2.unsign(cookie2).decode()
session2 = json.loads(data2)
assert 'user_id' in session2

# cookie values should differ
assert cookie1 != cookie2
