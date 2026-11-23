from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
resp = client.get('/auth/register')
assert resp.status_code == 200
assert b'name="username"' in resp.data
assert b'name="password"' in resp.data

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
resp = client.post('/auth/register', data={'username': '', 'password': 'secret'})
assert resp.status_code == 200
assert b'Username is required.' in resp.data

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
resp = client.post('/auth/register', data={'username': 'a', 'password': 'b'})
assert resp.status_code == 302
assert resp.headers.get('Location') == '/auth/login'
