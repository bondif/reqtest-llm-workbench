from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.post('/auth/register', data={'username': 'user1', 'password': 'pass'})
assert r.status_code == 302
r = client.post('/auth/login', data={'username': 'user1', 'password': 'pass'})
assert r.status_code == 302
r = client.get('/create')
assert r.status_code == 200
assert b'Create Post' in r.data
r = client.get('/create')
assert r.status_code == 200
assert b'Create Post' in r.data

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.post('/auth/register', data={'username': 'user2', 'password': 'pass'})
assert r.status_code == 302
r = client.get('/create')
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.post('/auth/register', data={'username': 'user3', 'password': 'pass'})
assert r.status_code == 302
r = client.post('/auth/login', data={'username': 'user3', 'password': 'pass'})
assert r.status_code == 302
r = client.get('/create')
assert r.status_code == 200
assert b'Create Post' in r.data
r = client.get('/auth/logout')
assert r.status_code == 302
r = client.get('/create')
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'
