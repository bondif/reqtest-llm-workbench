import os, tempfile
from flaskr import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
resp = client.post('/auth/register', data={'username': 'user_pos', 'password': 'Secret123'})
assert resp.status_code == 302
assert resp.headers.get('Location') == '/auth/login'

import os, tempfile
from flaskr import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
resp = client.post('/auth/register', data={'username': 'user_neg', 'password': ''})
assert resp.status_code == 200
assert b'Password' in resp.data

import os, tempfile
from flaskr import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
resp = client.post('/auth/register', data={'username': 'a', 'password': 'Pwd123'})
assert resp.status_code == 302
assert resp.headers.get('Location') == '/auth/login'
