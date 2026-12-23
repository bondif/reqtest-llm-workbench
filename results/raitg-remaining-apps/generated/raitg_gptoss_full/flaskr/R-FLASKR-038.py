from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# Register user
r = client.post('/auth/register', data={'username': 'user', 'password': 'pass'})
assert r.status_code == 302
# Login
r = client.post('/auth/login', data={'username': 'user', 'password': 'pass'})
assert r.status_code == 302
# GET create
r = client.get('/create')
assert r.status_code == 200
assert b'<form' in r.data
assert b'name="title"' in r.data

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# GET create without login
r = client.get('/create')
assert r.status_code == 302
assert r.headers['Location'].endswith('/auth/login')

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# Register user
r = client.post('/auth/register', data={'username': 'user', 'password': 'pass'})
assert r.status_code == 302
# Login
r = client.post('/auth/login', data={'username': 'user', 'password': 'pass'})
assert r.status_code == 302
# GET create
r = client.get('/create')
assert r.status_code == 200
assert r.data.count(b'name="title"') == 1
