from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.post('/auth/register', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302
r = client.post('/auth/login', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302
r = client.post('/create', data={'title': 'Test', 'body': 'Hello', 'tags': ''}, follow_redirects=True)
assert r.status_code == 200
assert b'Test' in r.data
r = client.get('/post/1')
assert r.status_code == 200
assert b'Hello' in r.data
assert os.path.exists(path)

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
os.unlink(path)
os.makedirs(path)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.post('/auth/register', data={'username': 'bob', 'password': 'secret'})
assert r.status_code == 500

from flaskr import create_app
import tempfile, os, sqlite3
from werkzeug.security import generate_password_hash
fd, path = tempfile.mkstemp(); os.close(fd)
conn = sqlite3.connect(path)
conn.execute('CREATE TABLE user (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL, password TEXT NOT NULL)')
conn.execute('INSERT INTO user (username, password) VALUES (?, ?)', ('carol', generate_password_hash('secret')))
conn.commit()
conn.close()
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.post('/auth/login', data={'username': 'carol', 'password': 'secret'})
assert r.status_code == 302
assert os.path.exists(path)
