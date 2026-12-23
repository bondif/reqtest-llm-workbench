import tempfile, os, sqlite3
from flaskr import create_app
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

# Register user
r = client.post('/auth/register', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'

# Login user
r = client.post('/auth/login', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302
assert r.headers['Location'] == '/'

# Create post
r = client.post('/post/new', data={'title': 'Hello', 'body': 'World'})
assert r.status_code == 302
assert r.headers['Location'] == '/'

# Retrieve post
r = client.get('/post/1')
assert r.status_code == 200
assert b'Hello' in r.data
assert b'World' in r.data

# Check database
conn = sqlite3.connect(path)
cur = conn.cursor()
cur.execute('SELECT COUNT(*) FROM posts')
count = cur.fetchone()[0]
conn.close()
assert count == 1

import tempfile, os
from flaskr import create_app
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

# Attempt to create post without login
r = client.post('/post/new', data={'title': 'NoAuth', 'body': 'Should fail'})
assert r.status_code == 401

import tempfile, os, sqlite3
from flaskr import create_app
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

# Register and login
client.post('/auth/register', data={'username': 'bob', 'password': 'secret'})
client.post('/auth/login', data={'username': 'bob', 'password': 'secret'})

# Create first post
client.post('/post/new', data={'title': 'First', 'body': 'One'})
# Create second post
client.post('/post/new', data={'title': 'Second', 'body': 'Two'})

# Check database counts
conn = sqlite3.connect(path)
cur = conn.cursor()
cur.execute('SELECT COUNT(*) FROM posts')
count = cur.fetchone()[0]
conn.close()
assert count == 2
