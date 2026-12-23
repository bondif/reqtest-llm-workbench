from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.get('/auth/register')
assert r.status_code == 200
assert r.headers['Content-Type'] == 'text/html; charset=utf-8'
assert b'<form' in r.data
assert b'name="username"' in r.data
assert b'name="password"' in r.data

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.get('/auth/register/')
assert r.status_code == 404

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.get('/auth/register')
assert r.status_code == 200
assert b'username' in r.data
assert b'password' in r.data
assert b'email' not in r.data
