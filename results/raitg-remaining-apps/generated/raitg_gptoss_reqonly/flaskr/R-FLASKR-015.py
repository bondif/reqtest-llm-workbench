import tempfile, os, sqlite3
from flaskr import create_app
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# register user
r = client.post('/auth/register', data={'username': 'alice', 'password': 'alice'})
assert r.status_code == 302
# login
r = client.post('/auth/login', data={'username': 'alice', 'password': 'alice'})
assert r.status_code == 302
# create post
r = client.post('/create', data={'title': 'Hello', 'body': 'World'})
assert r.status_code == 302
assert r.headers['Location'] == '/'
# verify DB
conn = sqlite3.connect(path)
cur = conn.cursor()
cur.execute('SELECT title, body, author_id FROM posts')
row = cur.fetchone()
assert row is not None
assert row[0] == 'Hello'
assert row[1] == 'World'
# get user id
cur.execute('SELECT id FROM users WHERE username = ?', ('alice',))
user_id = cur.fetchone()[0]
assert row[2] == user_id
conn.close()

import tempfile, os, sqlite3
from flaskr import create_app
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# register user
r = client.post('/auth/register', data={'username': 'bob', 'password': 'bob'})
assert r.status_code == 302
# login
r = client.post('/auth/login', data={'username': 'bob', 'password': 'bob'})
assert r.status_code == 302
# missing title
r = client.post('/create', data={'body': 'No title'})
assert r.status_code == 200
assert b'Title is required.' in r.data
# verify no post inserted
conn = sqlite3.connect(path)
cur = conn.cursor()
cur.execute('SELECT COUNT(*) FROM posts')
cnt = cur.fetchone()[0]
assert cnt == 0
conn.close()

import tempfile, os, sqlite3
from flaskr import create_app
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# register user
r = client.post('/auth/register', data={'username': 'charlie', 'password': 'charlie'})
assert r.status_code == 302
# login
r = client.post('/auth/login', data={'username': 'charlie', 'password': 'charlie'})
assert r.status_code == 302
# minimal title
r = client.post('/create', data={'title': 'a', 'body': 'b'})
assert r.status_code == 302
assert r.headers['Location'] == '/'
# verify DB
conn = sqlite3.connect(path)
cur = conn.cursor()
cur.execute('SELECT title, body FROM posts')
row = cur.fetchone()
assert row is not None
assert row[0] == 'a'
assert row[1] == 'b'
conn.close()
