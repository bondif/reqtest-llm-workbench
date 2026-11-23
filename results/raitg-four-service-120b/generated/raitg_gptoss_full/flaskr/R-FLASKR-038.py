from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# register user alice
r = client.post('/auth/register', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302
assert r.headers['Location'].endswith('/auth/login')
# login as alice
r = client.post('/auth/login', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302
assert r.headers['Location'] == '/'
# request the create‑post form
r = client.get('/create')
assert r.status_code == 200
assert b'<form' in r.data

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# request the create‑post form without logging in
r = client.get('/create')
assert r.status_code == 302
assert r.headers['Location'].endswith('/auth/login')

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# register user with minimal username length
r = client.post('/auth/register', data={'username': 'x', 'password': 'pw'})
assert r.status_code == 302
assert r.headers['Location'].endswith('/auth/login')
# login as the minimal user
r = client.post('/auth/login', data={'username': 'x', 'password': 'pw'})
assert r.status_code == 302
assert r.headers['Location'] == '/'
# request the create‑post form
r = client.get('/create')
assert r.status_code == 200
assert b'<form' in r.data
