import os, tempfile
from flaskr import create_app
fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# Register user
r = client.post('/auth/register', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302
# Login with correct credentials
r = client.post('/auth/login', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302
assert r.headers['Location'] == '/'

import os, tempfile
from flaskr import create_app
fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# Register user
r = client.post('/auth/register', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302
# Attempt login with wrong username
r = client.post('/auth/login', data={'username': 'bob', 'password': 'secret'})
assert r.status_code == 200
assert b'Incorrect username.' in r.data

import os, tempfile
from flaskr import create_app
fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# Register user
r = client.post('/auth/register', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302
# Attempt login with trailing space
r = client.post('/auth/login', data={'username': 'alice ', 'password': 'secret'})
assert r.status_code == 200
assert b'Incorrect username.' in r.data
