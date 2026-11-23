from flaskr import create_app
import tempfile, os
fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# register a user
r = client.post('/auth/register', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302
# login the user
r = client.post('/auth/login', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302
# authenticated GET /create
r = client.get('/create')
assert r.status_code == 200
assert b'<form' in r.data

from flaskr import create_app
import tempfile, os
fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# register a user (no login)
r = client.post('/auth/register', data={'username': 'bob', 'password': 'secret'})
assert r.status_code == 302
# unauthenticated GET /create
r = client.get('/create')
assert r.status_code == 302
# Flask‑Login redirects to /auth/login with next parameter
assert '/auth/login' in r.headers.get('Location', '')

from flaskr import create_app
import tempfile, os
fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# register and login
r = client.post('/auth/register', data={'username': 'carol', 'password': 'secret'})
assert r.status_code == 302
r = client.post('/auth/login', data={'username': 'carol', 'password': 'secret'})
assert r.status_code == 302
# POST to /create (method not allowed)
r = client.post('/create')
assert r.status_code == 405
