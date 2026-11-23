import os, tempfile, sqlite3
from flaskr import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
r = client.post('/auth/register', data={'username': 'alice', 'password': 'secret123'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'
conn = sqlite3.connect(db_path)
cur = conn.cursor()
cur.execute("SELECT password FROM user WHERE username = ?", ('alice',))
row = cur.fetchone()
assert row is not None
stored = row[0]
assert stored != 'secret123'
assert stored.startswith('pbkdf2')
conn.close()

import os, tempfile, sqlite3
from flaskr import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
r = client.post('/auth/register', data={'username': 'bob', 'password': ''})
assert r.status_code == 200
assert b'Password is required.' in r.data
conn = sqlite3.connect(db_path)
cur = conn.cursor()
cur.execute("SELECT id FROM user WHERE username = ?", ('bob',))
row = cur.fetchone()
assert row is None
conn.close()

import os, tempfile, sqlite3
from flaskr import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# register with single‑character password
r1 = client.post('/auth/register', data={'username': 'charlie', 'password': 'x'})
assert r1.status_code == 302
assert r1.headers['Location'] == '/auth/login'
# verify password is hashed
conn = sqlite3.connect(db_path)
cur = conn.cursor()
cur.execute("SELECT password FROM user WHERE username = ?", ('charlie',))
row = cur.fetchone()
assert row is not None
stored = row[0]
assert stored != 'x'
assert stored.startswith('pbkdf2')
conn.close()
# login with the same credentials
r2 = client.post('/auth/login', data={'username': 'charlie', 'password': 'x'})
assert r2.status_code == 302
assert r2.headers['Location'] == '/'
