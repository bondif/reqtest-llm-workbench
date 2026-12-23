import os, sqlite3, tempfile
from flaskr import create_app
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.post('/auth/register', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'
conn = sqlite3.connect(path)
cur = conn.cursor()
cur.execute("SELECT username FROM user WHERE username=?", ('alice',))
row = cur.fetchone()
assert row is not None
assert row[0] == 'alice'
conn.close()

import os, sqlite3, tempfile
from flaskr import create_app
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.post('/auth/register', data={'username': '', 'password': 'secret'})
assert r.status_code == 200
assert b'Username is required.' in r.data
conn = sqlite3.connect(path)
cur = conn.cursor()
cur.execute("SELECT COUNT(*) FROM user")
count = cur.fetchone()[0]
assert count == 0
conn.close()

import os, sqlite3, tempfile
from flaskr import create_app
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r1 = client.post('/auth/register', data={'username': 'dup', 'password': 'pw'})
assert r1.status_code == 302
r2 = client.post('/auth/register', data={'username': 'dup', 'password': 'pw'})
assert r2.status_code == 200
assert b'User dup is already registered.' in r2.data
conn = sqlite3.connect(path)
cur = conn.cursor()
cur.execute("SELECT COUNT(*) FROM user WHERE username=?", ('dup',))
cnt = cur.fetchone()[0]
assert cnt == 1
conn.close()
