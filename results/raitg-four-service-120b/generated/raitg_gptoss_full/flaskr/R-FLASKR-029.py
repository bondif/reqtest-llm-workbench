import os, tempfile
from flaskr import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# register user
r = client.post('/auth/register', data={'username': 'u', 'password': 'p'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'
# login user
r = client.post('/auth/login', data={'username': 'u', 'password': 'p'})
assert r.status_code == 302
assert r.headers['Location'] == '/'
# access protected route, should be allowed
r = client.get('/create')
assert r.status_code == 200
assert b'Create' in r.data

import os, tempfile
from flaskr import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# access protected route without authentication
r = client.get('/create')
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'

import os, tempfile
from flaskr import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# register and login
client.post('/auth/register', data={'username': 'b', 'password': 'p'})
client.post('/auth/login', data={'username': 'b', 'password': 'p'})
# confirm logged‑in access
r = client.get('/create')
assert r.status_code == 200
# logout
r = client.get('/auth/logout')
assert r.status_code == 302
assert r.headers['Location'] == '/'
# after logout, protected route should redirect
r = client.get('/create')
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'
