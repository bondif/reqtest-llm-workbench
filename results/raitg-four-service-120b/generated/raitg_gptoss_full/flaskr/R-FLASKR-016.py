import os, tempfile
from flaskr import create_app

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

# register user
r = client.post('/auth/register', data={'username': 'u1', 'password': 'p1'})
assert r.status_code == 302
# login user
r = client.post('/auth/login', data={'username': 'u1', 'password': 'p1'})
assert r.status_code == 302

# create post with valid title
r = client.post('/create', data={'title': 'Hello', 'body': 'World'}, follow_redirects=False)
assert r.status_code == 302
assert r.headers['Location'] == '/'

# follow redirect to index and verify title appears
r = client.get('/')
assert r.status_code == 200
assert b'Hello' in r.data

import os, tempfile
from flaskr import create_app

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

client.post('/auth/register', data={'username': 'u2', 'password': 'p2'})
client.post('/auth/login', data={'username': 'u2', 'password': 'p2'})

# attempt to create post without title
r = client.post('/create', data={'body': 'No title'}, follow_redirects=True)
assert r.status_code == 200
assert b'Title is required.' in r.data

import os, tempfile
from flaskr import create_app

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

client.post('/auth/register', data={'username': 'u3', 'password': 'p3'})
client.post('/auth/login', data={'username': 'u3', 'password': 'p3'})

# create post with minimal non‑empty title
r = client.post('/create', data={'title': 'A', 'body': ''}, follow_redirects=False)
assert r.status_code == 302
assert r.headers['Location'] == '/'

# verify the post appears on index
r = client.get('/')
assert r.status_code == 200
assert b'A' in r.data
