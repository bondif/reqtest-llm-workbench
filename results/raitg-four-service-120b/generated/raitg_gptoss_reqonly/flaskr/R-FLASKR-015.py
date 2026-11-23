from flaskr import create_app
import tempfile, os, sqlite3

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# register and login
client.post('/auth/register', data={'username': 'u', 'password': 'p'})
client.post('/auth/login', data={'username': 'u', 'password': 'p'})
# create post
title = "Hello"
body = "World"
resp = client.post('/create', data={'title': title, 'body': body})
assert resp.status_code == 302
assert resp.headers['Location'] == '/'
# verify DB row
conn = sqlite3.connect(db_path)
cur = conn.cursor()
cur.execute('SELECT title, body FROM post WHERE title = ?', (title,))
row = cur.fetchone()
assert row == (title, body)
conn.close()
os.unlink(db_path)

from flaskr import create_app
import tempfile, os, sqlite3

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
client.post('/auth/register', data={'username': 'u', 'password': 'p'})
client.post('/auth/login', data={'username': 'u', 'password': 'p'})
resp = client.post('/create', data={'title': '', 'body': 'No title'})
assert resp.status_code == 400
assert b'Title is required' in resp.data
conn = sqlite3.connect(db_path)
cur = conn.cursor()
cur.execute('SELECT COUNT(*) FROM post')
count = cur.fetchone()[0]
assert count == 0
conn.close()
os.unlink(db_path)

from flaskr import create_app
import tempfile, os, sqlite3

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
client.post('/auth/register', data={'username': 'u', 'password': 'p'})
client.post('/auth/login', data={'username': 'u', 'password': 'p'})
title = "A"
body = ""
resp = client.post('/create', data={'title': title, 'body': body})
assert resp.status_code == 302
assert resp.headers['Location'] == '/'
conn = sqlite3.connect(db_path)
cur = conn.cursor()
cur.execute('SELECT title, body FROM post WHERE title = ?', (title,))
row = cur.fetchone()
assert row == (title, body)
conn.close()
os.unlink(db_path)
