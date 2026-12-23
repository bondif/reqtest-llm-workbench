import tempfile, os
from flaskr import create_app
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.post('/auth/register', data={'username': 'user1', 'password': 'pass1'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'

import tempfile, os
from flaskr import create_app
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.post('/auth/register', data={'username': 'user2'})
assert r.status_code == 200
assert b'Password is required.' in r.data

import tempfile, os
from flaskr import create_app
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.post('/auth/register', data={'username': 'user3', 'password': ''})
assert r.status_code == 200
assert b'Password is required.' in r.data
