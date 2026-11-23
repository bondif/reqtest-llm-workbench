import os, tempfile
from flaskr import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
resp = client.get('/auth/register')
assert resp.status_code == 200
assert b'<form' in resp.data
assert b'name="username"' in resp.data

import os, tempfile
from flaskr import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
resp = client.post('/auth/register')
assert resp.status_code == 405

import os, tempfile
from flaskr import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
r1 = client.get('/auth/register')
r2 = client.get('/auth/register/')
assert r1.status_code == 200
assert r2.status_code == 200
assert r1.data == r2.data
