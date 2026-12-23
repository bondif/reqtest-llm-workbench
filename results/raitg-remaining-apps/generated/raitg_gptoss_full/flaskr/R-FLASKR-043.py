import tempfile, os
from flaskr import create_app

fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

r = client.post('/auth/register', data={'username': 'user1', 'password': 'pass1'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'

r = client.post('/auth/login', data={'username': 'user1', 'password': 'pass1'})
assert r.status_code == 302
assert r.headers['Location'] == '/'
cookie = r.headers.get('Set-Cookie')
assert cookie is not None
assert cookie.startswith('session=')
value = cookie.split(';')[0].split('=')[1]
assert value != ''
assert 'HttpOnly' in cookie

import tempfile, os
from flaskr import create_app

fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

r = client.post('/auth/register', data={'username': 'user2', 'password': 'pass2'})
assert r.status_code == 302

r = client.post('/auth/login', data={'username': 'user2', 'password': 'wrong'})
assert r.status_code == 200
assert 'Set-Cookie' not in r.headers

import tempfile, os
from flaskr import create_app

fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

r = client.post('/auth/register', data={'username': 'user3', 'password': 'pass3'})
assert r.status_code == 302

r = client.post('/auth/login', data={'username': 'user3', 'password': 'pass3'})
assert r.status_code == 302

r = client.get('/auth/logout')
assert r.status_code == 302
assert r.headers['Location'] == '/'
cookie = r.headers.get('Set-Cookie')
assert cookie is not None
assert cookie.startswith('session=;')
assert 'Expires=' in cookie
assert 'Thu, 01 Jan 1970' in cookie
assert 'HttpOnly' in cookie
