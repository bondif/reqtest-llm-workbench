import os, tempfile, sqlite3
from flaskr import create_app

# create temporary database file
fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

# register user 'alice'
resp = client.post('/auth/register', data={'username': 'alice', 'password': 'secret'})
assert resp.status_code == 302
assert resp.headers['Location'] == '/auth/login'

# login user
resp = client.post('/auth/login', data={'username': 'alice', 'password': 'secret'})
assert resp.status_code == 302
assert resp.headers['Location'] == '/'

# create a post with title 'T' and body 'B'
resp = client.post('/create', data={'title': 'T', 'body': 'B'})
assert resp.status_code == 302
assert resp.headers['Location'] == '/'

# verify sqlite file exists
assert os.path.isfile(db_path)

# query persisted data directly
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
user = conn.execute('SELECT * FROM user WHERE username = ?', ('alice',)).fetchone()
assert user is not None
assert user['username'] == 'alice'
post = conn.execute('SELECT * FROM post WHERE title = ?', ('T',)).fetchone()
assert post is not None
assert post['title'] == 'T'
assert post['author_id'] == user['id']
conn.close()

import os, tempfile, sqlite3
from flaskr import create_app

fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

# first registration succeeds
r1 = client.post('/auth/register', data={'username': 'bob', 'password': 'pw'})
assert r1.status_code == 302
assert r1.headers['Location'] == '/auth/login'

# second registration should fail with flash message
r2 = client.post('/auth/register', data={'username': 'bob', 'password': 'pw'})
assert r2.status_code == 200
assert b'already registered' in r2.data

# verify only one user row exists
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
users = conn.execute('SELECT * FROM user WHERE username = ?', ('bob',)).fetchall()
assert len(users) == 1
assert users[0]['username'] == 'bob'
conn.close()

import os, tempfile, sqlite3
from flaskr import create_app

fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

# register and login user 'carol'
client.post('/auth/register', data={'username': 'carol', 'password': 'pw'})
client.post('/auth/login', data={'username': 'carol', 'password': 'pw'})

# attempt to create post with empty title
resp_empty = client.post('/create', data={'title': '', 'body': 'body'})
assert resp_empty.status_code == 200
assert b'Title is required.' in resp_empty.data

# attempt to create post with single-character title
resp_ok = client.post('/create', data={'title': 'X', 'body': 'body'})
assert resp_ok.status_code == 302
assert resp_ok.headers['Location'] == '/'

# verify post persisted
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
post = conn.execute('SELECT * FROM post WHERE title = ?', ('X',)).fetchone()
assert post is not None
assert post['title'] == 'X'
conn.close()
