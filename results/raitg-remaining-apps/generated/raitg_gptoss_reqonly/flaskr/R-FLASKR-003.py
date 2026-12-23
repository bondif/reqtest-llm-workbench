from flaskr import create_app
import tempfile, os, sqlite3
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.post('/auth/register', data={'username': 'user1', 'password': 'pass1'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'
conn = sqlite3.connect(path)
cur = conn.cursor()
cur.execute('SELECT username, password FROM user WHERE username = ?', ('user1',))
row = cur.fetchone()
assert row is not None
assert row[0] == 'user1'
assert row[1] != 'pass1'
assert row[1].startswith('pbkdf2')
conn.close()
os.remove(path)

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.post('/auth/register', data={'username': '', 'password': 'pass1'})
assert r.status_code == 400
assert b'Username is required.' in r.data
os.remove(path)

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r1 = client.post('/auth/register', data={'username': 'user2', 'password': 'pass2'})
assert r1.status_code == 302
r2 = client.post('/auth/register', data={'username': 'user2', 'password': 'pass3'})
assert r2.status_code == 400
assert b'already registered' in r2.data
os.remove(path)
