import os, tempfile
from flaskr import create_app
fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
resp = client.post('/auth/register', data={'username': 'alice', 'password': 'secret'})
assert resp.status_code == 302
assert resp.headers.get('Location') == '/auth/login'
os.unlink(db_path)

import os, tempfile
from flaskr import create_app
fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# first registration succeeds
first = client.post('/auth/register', data={'username': 'bob', 'password': 'pw'})
assert first.status_code == 302
# duplicate registration triggers error handling
second = client.post('/auth/register', data={'username': 'bob', 'password': 'pw'})
assert second.status_code == 200
assert b'User bob is already registered.' in second.data
os.unlink(db_path)

import os, tempfile
from flaskr import create_app
fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# first minimal username registration
r1 = client.post('/auth/register', data={'username': 'x', 'password': 'p'})
assert r1.status_code == 302
assert r1.headers.get('Location') == '/auth/login'
# duplicate minimal username
r2 = client.post('/auth/register', data={'username': 'x', 'password': 'p'})
assert r2.status_code == 200
assert b'User x is already registered.' in r2.data
os.unlink(db_path)
