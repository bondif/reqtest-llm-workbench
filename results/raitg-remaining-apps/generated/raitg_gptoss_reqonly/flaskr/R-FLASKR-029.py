from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# register
r = client.post('/auth/register', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302
# login
r = client.post('/auth/login', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302
# request index
r = client.get('/')
assert r.status_code == 200
assert b'Hello, alice!' in r.data

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.get('/')
assert r.status_code == 200
assert b'Hello, Guest!' in r.data

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# register
r = client.post('/auth/register', data={'username': 'bob', 'password': 'secret'})
assert r.status_code == 302
# login
r = client.post('/auth/login', data={'username': 'bob', 'password': 'secret'})
assert r.status_code == 302
# request login again
r = client.get('/auth/login')
assert r.status_code == 302
assert r.headers['Location'] == '/'
