import os, tempfile
from flaskr import create_app
from flaskr.db import init_db

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
with app.app_context():
    init_db()
client = app.test_client()

# register user alice
r = client.post('/auth/register', data={'username': 'alice', 'password': 'alice'})
assert r.status_code == 302
# login as alice
r = client.post('/auth/login', data={'username': 'alice', 'password': 'alice'})
assert r.status_code == 302
# request the create page
r = client.get('/create')
assert r.status_code == 200
assert b'<form' in r.data

import os, tempfile
from flaskr import create_app
from flaskr.db import init_db

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
with app.app_context():
    init_db()
client = app.test_client()

# request the create page as anonymous
r = client.get('/create')
assert r.status_code == 302
assert r.headers['Location'].endswith('/auth/login')

import os, tempfile
from flaskr import create_app
from flaskr.db import init_db

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
with app.app_context():
    init_db()
client = app.test_client()

# register and login as bob
r = client.post('/auth/register', data={'username': 'bob', 'password': 'bob'})
assert r.status_code == 302
r = client.post('/auth/login', data={'username': 'bob', 'password': 'bob'})
assert r.status_code == 302
# logout
r = client.get('/auth/logout')
assert r.status_code == 302
# request create as anonymous
r = client.get('/create')
assert r.status_code == 302
assert r.headers['Location'].endswith('/auth/login')
