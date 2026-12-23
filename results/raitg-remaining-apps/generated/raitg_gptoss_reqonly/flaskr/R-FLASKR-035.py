from flaskr import create_app
import tempfile, os, sqlite3
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
username = 'user1'
password = 'secret'
r = client.post('/auth/register', data={'username': username, 'password': password})
assert r.status_code == 302
conn = sqlite3.connect(path)
cur = conn.cursor()
cur.execute('SELECT password FROM user WHERE username=?', (username,))
row = cur.fetchone()
assert row is not None
stored = row[0]
assert stored != password
assert stored.startswith('pbkdf2:sha256:')

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.post('/auth/register', data={'username': 'user2', 'password': ''})
assert r.status_code == 400

from flaskr import create_app
import tempfile, os, sqlite3
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
username = 'user3'
password = 'a'
r = client.post('/auth/register', data={'username': username, 'password': password})
assert r.status_code == 302
conn = sqlite3.connect(path)
cur = conn.cursor()
cur.execute('SELECT password FROM user WHERE username=?', (username,))
row = cur.fetchone()
assert row is not None
stored = row[0]
assert stored != password
assert stored.startswith('pbkdf2:sha256:')
