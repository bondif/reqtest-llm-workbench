import tempfile, os
from flaskr import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# register a known user
r = client.post('/auth/register', data={'username': 'validuser', 'password': 'validpass'})
assert r.status_code == 302
assert r.headers.get('Location') == '/auth/login'
# login with correct credentials
r = client.post('/auth/login', data={'username': 'validuser', 'password': 'validpass'})
assert r.status_code == 200
assert b'Incorrect username.' not in r.data
assert b'Logout' in r.data

import tempfile, os
from flaskr import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# register a known user
r = client.post('/auth/register', data={'username': 'validuser', 'password': 'validpass'})
assert r.status_code == 302
assert r.headers.get('Location') == '/auth/login'
# attempt login with unknown username
r = client.post('/auth/login', data={'username': 'nosuch', 'password': 'validpass'})
assert r.status_code == 200
assert b'Incorrect username.' in r.data

import tempfile, os
from flaskr import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# register a minimal‑length user
r = client.post('/auth/register', data={'username': 'a', 'password': 'a'})
assert r.status_code == 302
assert r.headers.get('Location') == '/auth/login'
# login with another minimal‑length unknown username
r = client.post('/auth/login', data={'username': 'b', 'password': 'a'})
assert r.status_code == 200
assert b'Incorrect username.' in r.data
