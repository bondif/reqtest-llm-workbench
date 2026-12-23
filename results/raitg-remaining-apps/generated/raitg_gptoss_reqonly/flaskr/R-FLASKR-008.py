import tempfile, os
from flaskr import create_app

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

# register user
r = client.post('/auth/register', data={'username': 'user1', 'password': 'pass1'})
assert r.status_code == 302

# login
r = client.post('/auth/login', data={'username': 'user1', 'password': 'pass1'})
assert r.status_code == 302
assert r.headers['Location'] == '/'
cookie = r.headers.get('Set-Cookie', '')
assert 'session=' in cookie
value = cookie.split('session=')[1].split(';')[0]
assert value != ''

import tempfile, os
from flaskr import create_app

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

# register user
r = client.post('/auth/register', data={'username': 'user2', 'password': 'pass2'})
assert r.status_code == 302

# login with wrong password
r = client.post('/auth/login', data={'username': 'user2', 'password': 'wrong'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'
cookie = r.headers.get('Set-Cookie', '')
assert 'session=' not in cookie

import tempfile, os
from flaskr import create_app

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

# register user
r = client.post('/auth/register', data={'username': 'user3', 'password': 'pass3'})
assert r.status_code == 302

# login
r = client.post('/auth/login', data={'username': 'user3', 'password': 'pass3'})
assert r.status_code == 302
assert r.headers['Location'] == '/'
cookie = r.headers.get('Set-Cookie', '')
assert 'session=' in cookie
value = cookie.split('session=')[1].split(';')[0]
assert len(value) > 0
