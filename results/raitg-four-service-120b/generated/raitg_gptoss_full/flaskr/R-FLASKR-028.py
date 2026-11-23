import os, tempfile
from flaskr import create_app
from flaskr import db as flaskr_db

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
with app.app_context():
    flaskr_db.init_db()
client = app.test_client()
# register user alice
r = client.post('/auth/register', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'
# login alice
r = client.post('/auth/login', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302
assert r.headers['Location'] == '/'
# access protected endpoint /create
r = client.get('/create')
assert r.status_code == 200
assert b'<form' in r.data

import os, tempfile
from flaskr import create_app
from flaskr import db as flaskr_db

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
with app.app_context():
    flaskr_db.init_db()
client = app.test_client()
# attempt to access protected endpoint without login
r = client.get('/create')
assert r.status_code == 302
assert r.headers['Location'].endswith('/auth/login')

import os, tempfile
from flaskr import create_app
from flaskr import db as flaskr_db

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
with app.app_context():
    flaskr_db.init_db()
client = app.test_client()
# register and login bob
client.post('/auth/register', data={'username': 'bob', 'password': 'pwd'})
client.post('/auth/login', data={'username': 'bob', 'password': 'pwd'})
# first non‑protected request
r1 = client.get('/hello')
assert r1.status_code == 200
assert b'Hello, World!' in r1.data
# second protected request, session should still be present
r2 = client.get('/create')
assert r2.status_code == 200
assert b'<form' in r2.data
# logout clears session
r3 = client.get('/auth/logout')
assert r3.status_code == 302
assert r3.headers['Location'] == '/'
# after logout, protected endpoint redirects to login
r4 = client.get('/create')
assert r4.status_code == 302
assert r4.headers['Location'].endswith('/auth/login')
