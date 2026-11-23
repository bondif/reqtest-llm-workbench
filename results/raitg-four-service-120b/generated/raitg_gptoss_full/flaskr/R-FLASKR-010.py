import os, tempfile
from flaskr import create_app
from flaskr.db import init_db
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
with app.app_context():
    init_db()
client = app.test_client()
# register a user
r = client.post('/auth/register', data={'username': 'alice', 'password': 'correctpw'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'
# login with correct password
r = client.post('/auth/login', data={'username': 'alice', 'password': 'correctpw'})
assert r.status_code == 302
assert r.headers['Location'] == '/'

import os, tempfile
from flaskr import create_app
from flaskr.db import init_db
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
with app.app_context():
    init_db()
client = app.test_client()
# register a user
r = client.post('/auth/register', data={'username': 'bob', 'password': 'rightpw'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'
# login with incorrect password
r = client.post('/auth/login', data={'username': 'bob', 'password': 'wrongpw'})
assert r.status_code == 200
assert b'Incorrect password.' in r.data

import os, tempfile
from flaskr import create_app
from flaskr.db import init_db
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
with app.app_context():
    init_db()
client = app.test_client()
# register a user
r = client.post('/auth/register', data={'username': 'carol', 'password': 'nonempty'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'
# login with empty password (boundary case)
r = client.post('/auth/login', data={'username': 'carol', 'password': ''})
assert r.status_code == 200
assert b'Incorrect password.' in r.data
