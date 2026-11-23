import tempfile, os
from flaskr import create_app, db as flaskr_db
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
with app.app_context():
    flaskr_db.init_db()
client = app.test_client()
# register a user
r = client.post('/auth/register', data={'username': 'testuser', 'password': 'testpass'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'
# login with correct credentials
r = client.post('/auth/login', data={'username': 'testuser', 'password': 'testpass'})
assert r.status_code == 302
assert r.headers['Location'] == '/'  # redirect to index
assert 'session' in r.headers.get('Set-Cookie', '')

import tempfile, os
from flaskr import create_app, db as flaskr_db
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
with app.app_context():
    flaskr_db.init_db()
client = app.test_client()
# login with unknown username
r = client.post('/auth/login', data={'username': 'nosuch', 'password': 'any'})
assert r.status_code == 200
assert b'Incorrect username.' in r.data

import tempfile, os
from flaskr import create_app, db as flaskr_db
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
with app.app_context():
    flaskr_db.init_db()
client = app.test_client()
# register a normal user so the DB has entries
r = client.post('/auth/register', data={'username': 'u', 'password': 'p'})
assert r.status_code == 302
# login with empty username (boundary case)
r = client.post('/auth/login', data={'username': '', 'password': 'any'})
assert r.status_code == 200
assert b'Incorrect username.' in r.data
