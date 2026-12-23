from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.get('/auth/register')
assert r.status_code == 200
assert b'name="username"' in r.data
assert b'name="password"' in r.data

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.get('/auth/register')
assert r.status_code == 200
assert b'name="email"' not in r.data

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.get('/auth/register')
assert r.status_code == 200
assert r.data.count(b'name="username"') == 1
assert r.data.count(b'name="password"') == 1
assert r.data.count(b'name="') == 2
