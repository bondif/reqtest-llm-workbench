import tempfile, os, sqlite3
from flaskr import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# register and login author
client.post('/auth/register', data={'username': 'author', 'password': 'pw'})
client.post('/auth/login', data={'username': 'author', 'password': 'pw'})
# create a post
client.post('/create', data={'title': 'orig', 'body': 'orig body'})
# fetch post id
conn = sqlite3.connect(db_path)
post_id = conn.execute('SELECT id FROM post WHERE title = ?', ('orig',)).fetchone()[0]
conn.close()
# update post
resp = client.post(f'/{post_id}/update', data={'title': 'new', 'body': 'new body'})
assert resp.status_code == 302
assert resp.headers['Location'] == '/'
# verify DB updated
conn = sqlite3.connect(db_path)
row = conn.execute('SELECT title, body FROM post WHERE id = ?', (post_id,)).fetchone()
conn.close()
assert row == ('new', 'new body')

import tempfile, os, sqlite3
from flaskr import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# author creates post
client.post('/auth/register', data={'username': 'author', 'password': 'pw'})
client.post('/auth/login', data={'username': 'author', 'password': 'pw'})
client.post('/create', data={'title': 'orig', 'body': 'orig body'})
conn = sqlite3.connect(db_path)
post_id = conn.execute('SELECT id FROM post WHERE title = ?', ('orig',)).fetchone()[0]
conn.close()
# logout author and login hacker
client.get('/auth/logout')
client.post('/auth/register', data={'username': 'hacker', 'password': 'pw'})
client.post('/auth/login', data={'username': 'hacker', 'password': 'pw'})
# attempt unauthorized update
resp = client.post(f'/{post_id}/update', data={'title': 'hacked', 'body': 'hacked body'})
assert resp.status_code == 403

import tempfile, os, sqlite3
from flaskr import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
client.post('/auth/register', data={'username': 'author', 'password': 'pw'})
client.post('/auth/login', data={'username': 'author', 'password': 'pw'})
client.post('/create', data={'title': 'orig', 'body': 'orig body'})
conn = sqlite3.connect(db_path)
post_id = conn.execute('SELECT id FROM post WHERE title = ?', ('orig',)).fetchone()[0]
conn.close()
resp = client.post(f'/{post_id}/update', data={'title': 'a', 'body': 'b'})
assert resp.status_code == 302
assert resp.headers['Location'] == '/'
conn = sqlite3.connect(db_path)
row = conn.execute('SELECT title, body FROM post WHERE id = ?', (post_id,)).fetchone()
conn.close()
assert row == ('a', 'b')
