import tempfile, os, sqlite3
from app import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
r = client.post('/auth/register', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302
r = client.post('/auth/login', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302
r = client.post('/create', data={'title': 'Hello', 'body': 'World'}, follow_redirects=True)
assert r.status_code == 200
conn = sqlite3.connect(db_path)
row = conn.execute('SELECT title, body FROM post WHERE title=?', ('Hello',)).fetchone()
assert row == ('Hello', 'World')
conn.close()

import tempfile, os
from app import create_app
tmp_dir = tempfile.mkdtemp()
app = create_app({'TESTING': True, 'DATABASE': tmp_dir})
client = app.test_client()
r = client.get('/')
assert r.status_code == 500

import tempfile, os, sqlite3
from app import create_app, init_db
from werkzeug.security import generate_password_hash
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
with app.app_context():
    init_db()
    conn = sqlite3.connect(db_path)
    conn.execute('INSERT INTO user (username, password) VALUES (?, ?)', ('bob', generate_password_hash('secret')))
    conn.commit()
    conn.close()
client = app.test_client()
r = client.post('/auth/login', data={'username': 'bob', 'password': 'secret'})
assert r.status_code == 302
