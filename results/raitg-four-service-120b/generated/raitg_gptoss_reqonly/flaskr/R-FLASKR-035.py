import tempfile, os, sqlite3
from flaskr import create_app
from werkzeug.security import check_password_hash
fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
resp = client.post('/auth/register', data={'username': 'alice', 'password': 'Secret123'})
assert resp.status_code == 302
assert resp.headers.get('Location') == '/auth/login'
conn = sqlite3.connect(db_path)
cur = conn.cursor()
cur.execute('SELECT password FROM user WHERE username = ?', ('alice',))
row = cur.fetchone()
conn.close()
assert row is not None
stored_hash = row[0]
assert stored_hash.startswith('pbkdf2:sha256:')
assert check_password_hash(stored_hash, 'Secret123') is True

import tempfile, os
from flaskr import create_app
fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
resp = client.post('/auth/register', data={'username': 'bob', 'password': ''})
assert resp.status_code == 200
assert b'Password is required.' in resp.data

import tempfile, os, sqlite3
from flaskr import create_app
from werkzeug.security import check_password_hash
fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
resp = client.post('/auth/register', data={'username': 'charlie', 'password': 'a'})
assert resp.status_code == 302
assert resp.headers.get('Location') == '/auth/login'
conn = sqlite3.connect(db_path)
cur = conn.cursor()
cur.execute('SELECT password FROM user WHERE username = ?', ('charlie',))
row = cur.fetchone()
conn.close()
assert row is not None
stored_hash = row[0]
assert stored_hash.startswith('pbkdf2:sha256:')
assert check_password_hash(stored_hash, 'a') is True
