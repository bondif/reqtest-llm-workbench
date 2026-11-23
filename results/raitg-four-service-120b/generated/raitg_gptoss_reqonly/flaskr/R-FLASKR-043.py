from flaskr import create_app
import tempfile, os
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# register a new user
r = client.post('/auth/register', data={'username': 'bob', 'password': 'secret'})
assert r.status_code == 302
# login with the same user
r = client.post('/auth/login', data={'username': 'bob', 'password': 'secret'})
assert r.status_code == 302
cookie = r.headers.get('Set-Cookie')
assert cookie is not None
assert 'HttpOnly' in cookie

from flaskr import create_app
import tempfile, os
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# attempt to register with missing username
r = client.post('/auth/register', data={'username': '', 'password': 'secret'})
assert r.status_code == 200
assert r.headers.get('Set-Cookie') is None
assert b'Username is required.' in r.data

from flaskr import create_app
import tempfile, os, re
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
client.post('/auth/register', data={'username': 'alice', 'password': 'pwd'})
r = client.post('/auth/login', data={'username': 'alice', 'password': 'pwd'})
assert r.status_code == 302
cookie = r.headers.get('Set-Cookie')
assert cookie is not None
assert cookie.rstrip().endswith('; HttpOnly')
assert len(re.findall(r'HttpOnly', cookie)) == 1
