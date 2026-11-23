from flaskr import create_app, db as flaskr_db
import tempfile, os
fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    flaskr_db.init_db()
client = app.test_client()
# happy‑path registration
r = client.post('/auth/register', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'
# verify user persisted with hashed password
with app.app_context():
    row = flaskr_db.get_db().execute('SELECT * FROM user WHERE username = ?', ('alice',)).fetchone()
    assert row is not None
    from werkzeug.security import check_password_hash
    assert check_password_hash(row['password'], 'secret')
    assert row['password'] != 'secret'

from flaskr import create_app, db as flaskr_db
import tempfile, os
fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    flaskr_db.init_db()
client = app.test_client()
# missing username triggers validation error
r = client.post('/auth/register', data={'username': '', 'password': 'secret'})
assert r.status_code == 200
assert b'Username is required.' in r.data
# ensure no user was inserted
with app.app_context():
    cnt = flaskr_db.get_db().execute('SELECT COUNT(*) FROM user').fetchone()[0]
    assert cnt == 0

from flaskr import create_app, db as flaskr_db
import tempfile, os
fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    flaskr_db.init_db()
client = app.test_client()
# first registration should succeed
r1 = client.post('/auth/register', data={'username': 'bob', 'password': 'pwd'})
assert r1.status_code == 302
assert r1.headers['Location'] == '/auth/login'
# second registration with same username should fail
r2 = client.post('/auth/register', data={'username': 'bob', 'password': 'other'})
assert r2.status_code == 200
assert b'already registered' in r2.data
# verify only one user row exists for 'bob'
with app.app_context():
    cnt = flaskr_db.get_db().execute('SELECT COUNT(*) FROM user WHERE username = ?', ('bob',)).fetchone()[0]
    assert cnt == 1
