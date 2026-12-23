import tempfile, os
from flaskr import create_app

# Setup temporary database
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

# Register a user
r = client.post('/auth/register', data={'username': 'alice', 'password': 'secret'}, follow_redirects=True)
assert r.status_code == 200

# Log in
r = client.post('/auth/login', data={'username': 'alice', 'password': 'secret'}, follow_redirects=True)
assert r.status_code == 200

# Access create form
r = client.get('/create')
assert r.status_code == 200
assert b'Create Post' in r.data


import tempfile, os
from flaskr import create_app

# Setup temporary database
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

# Attempt to access create form without logging in
r = client.get('/create')
assert r.status_code == 302
assert r.headers['Location'].endswith('/auth/login')


import tempfile, os
from flaskr import create_app

# Setup temporary database
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

# Register a user
r = client.post('/auth/register', data={'username': 'bob', 'password': 'secret'}, follow_redirects=True)
assert r.status_code == 200

# Log in
r = client.post('/auth/login', data={'username': 'bob', 'password': 'secret'}, follow_redirects=True)
assert r.status_code == 200

# Log out
r = client.get('/auth/logout', follow_redirects=True)
assert r.status_code == 200

# Attempt to access create form after logout
r = client.get('/create')
assert r.status_code == 302
assert r.headers['Location'].endswith('/auth/login')
