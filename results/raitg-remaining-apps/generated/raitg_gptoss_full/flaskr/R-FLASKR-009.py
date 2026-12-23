import tempfile, os
from flaskr import create_app, db

fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
with app.app_context():
    db.init_db()
# register user
client.post('/auth/register', data={'username': 'alice', 'password': 'secret'})
# login with wrong username
r = client.post('/auth/login', data={'username': 'bob', 'password': 'secret'})
assert r.status_code == 200
assert b'Incorrect username.' in r.data

import tempfile, os
from flaskr import create_app, db

fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
with app.app_context():
    db.init_db()
# register user
client.post('/auth/register', data={'username': 'alice', 'password': 'secret'})
# login with wrong username
r = client.post('/auth/login', data={'username': 'bob', 'password': 'secret'})
assert r.status_code == 200
assert 'Location' not in r.headers
assert b'Incorrect username.' in r.data

import tempfile, os
from flaskr import create_app, db

fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
with app.app_context():
    db.init_db()
# login with empty username
r = client.post('/auth/login', data={'username': '', 'password': 'secret'})
assert r.status_code == 200
assert b'Incorrect username.' in r.data
