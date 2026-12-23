from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.post('/auth/register', data={'username': 'user1', 'password': 'pass1'})
assert r.status_code == 302
r = client.post('/auth/login', data={'username': 'user1', 'password': 'pass1'})
assert r.status_code == 302
cookie = r.headers.get('Set-Cookie')
assert cookie is not None
assert cookie.startswith('session=')
assert 'HttpOnly' in cookie

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.get('/auth/logout')
assert r.status_code == 302
assert 'Location' in r.headers
assert r.headers['Location'] == '/auth/login'
assert 'Set-Cookie' not in r.headers

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.post('/auth/register', data={'username': 'user2', 'password': 'pass2'})
assert r.status_code == 302
r = client.post('/auth/login', data={'username': 'user2', 'password': 'pass2'})
assert r.status_code == 302
r = client.get('/auth/logout')
assert r.status_code == 302
r = client.get('/auth/logout')
assert r.status_code == 302
assert 'Set-Cookie' not in r.headers
