import os, tempfile, sqlite3
from flaskr import create_app

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

# register and login author
client.post('/auth/register', data={'username': 'author', 'password': 'pw'})
client.post('/auth/login', data={'username': 'author', 'password': 'pw'})

# create a post
client.post('/create', data={'title': 'orig', 'body': 'body'})

# fetch post id
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
post = conn.execute('SELECT id FROM post WHERE title = ?', ('orig',)).fetchone()
post_id = post['id']

# update the post
resp = client.post(f'/{post_id}/update', data={'title': 'new', 'body': 'newbody'})
assert resp.status_code == 302
assert resp.headers['Location'] == '/'

# verify DB update
row = conn.execute('SELECT title, body FROM post WHERE id = ?', (post_id,)).fetchone()
assert row['title'] == 'new'
assert row['body'] == 'newbody'
conn.close()
os.unlink(db_path)

import os, tempfile, sqlite3
from flaskr import create_app

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

# author registers, logs in, creates post
client.post('/auth/register', data={'username': 'author', 'password': 'pw'})
client.post('/auth/login', data={'username': 'author', 'password': 'pw'})
client.post('/create', data={'title': 'orig', 'body': 'body'})

# fetch post id
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
post = conn.execute('SELECT id FROM post WHERE title = ?', ('orig',)).fetchone()
post_id = post['id']

# logout author
client.get('/auth/logout')

# intruder registers and logs in
client.post('/auth/register', data={'username': 'intruder', 'password': 'pw'})
client.post('/auth/login', data={'username': 'intruder', 'password': 'pw'})

# attempt update as intruder
resp = client.post(f'/{post_id}/update', data={'title': 'hacked', 'body': 'hackedbody'})
assert resp.status_code == 403

# verify DB unchanged
row = conn.execute('SELECT title, body FROM post WHERE id = ?', (post_id,)).fetchone()
assert row['title'] == 'orig'
assert row['body'] == 'body'
conn.close()
os.unlink(db_path)

import os, tempfile, sqlite3
from flaskr import create_app

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

# register and login author
client.post('/auth/register', data={'username': 'author', 'password': 'pw'})
client.post('/auth/login', data={'username': 'author', 'password': 'pw'})

# create a post
client.post('/create', data={'title': 'orig', 'body': 'body'})

# fetch post id
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
post = conn.execute('SELECT id FROM post WHERE title = ?', ('orig',)).fetchone()
post_id = post['id']

# attempt update with empty title
resp = client.post(f'/{post_id}/update', data={'title': '', 'body': 'newbody'})
assert resp.status_code == 200
assert b'Title is required.' in resp.data

# verify DB unchanged
row = conn.execute('SELECT title, body FROM post WHERE id = ?', (post_id,)).fetchone()
assert row['title'] == 'orig'
assert row['body'] == 'body'
conn.close()
os.unlink(db_path)
