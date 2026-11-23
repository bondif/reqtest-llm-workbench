import os, tempfile
from flaskr import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
resp = client.post('/auth/register', data={'username': 'alice', 'password': 's3cr3t'})
assert resp.status_code == 302
assert resp.headers['Location'] == '/auth/login'
os.unlink(db_path)

import os, tempfile
from flaskr import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
resp = client.post('/auth/register', data={'username': 'bob', 'password': ''})
assert resp.status_code == 200
assert b'Password is required.' in resp.data
os.unlink(db_path)

import os, tempfile
from flaskr import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
resp = client.post('/auth/register', data={'username': 'charlie', 'password': 'x'})
assert resp.status_code == 302
assert resp.headers['Location'] == '/auth/login'
os.unlink(db_path)
