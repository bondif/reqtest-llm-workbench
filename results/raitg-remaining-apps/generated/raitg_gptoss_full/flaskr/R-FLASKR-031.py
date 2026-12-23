import os, tempfile
from flaskr import create_app
from flaskr.db import init_db, get_db

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

with app.app_context():
    init_db()

r = client.post('/auth/register', data={'username': 'user1', 'password': 'pass'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'

assert os.path.exists(db_path)

with app.app_context():
    db = get_db()
    user = db.execute('SELECT * FROM user WHERE username = ?', ('user1',)).fetchone()
    assert user is not None
    assert user['username'] == 'user1'


import os, tempfile
from flaskr import create_app

db_dir = tempfile.mkdtemp()
app = create_app({'TESTING': True, 'DATABASE': db_dir})
client = app.test_client()

r = client.post('/auth/register', data={'username': 'user2', 'password': 'pass'})
assert r.status_code == 500


import os, tempfile
from flaskr import create_app
from flaskr.db import init_db, get_db

fd, db_path = tempfile.mkstemp()
os.close(fd)
app0 = create_app({'TESTING': True, 'DATABASE': db_path})
with app0.app_context():
    init_db()
    db = get_db()
    db.execute('INSERT INTO user (username, password) VALUES (?, ?)', ('existing', 'pw'))
    db.commit()

app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

r = client.post('/auth/register', data={'username': 'newuser', 'password': 'pw'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'

with app.app_context():
    db = get_db()
    users = db.execute('SELECT username FROM user').fetchall()
    usernames = [u['username'] for u in users]
    assert 'existing' in usernames
    assert 'newuser' in usernames
