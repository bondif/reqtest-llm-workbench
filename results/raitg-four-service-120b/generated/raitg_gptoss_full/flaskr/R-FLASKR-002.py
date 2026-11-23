import tempfile, os
fd, path = tempfile.mkstemp()
os.close(fd)
from flaskr import create_app
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
resp = client.get('/auth/register')
assert resp.status_code == 200
assert b'<form' in resp.data

import tempfile, os
fd, path = tempfile.mkstemp()
os.close(fd)
from flaskr import create_app
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
resp = client.delete('/auth/register')
assert resp.status_code == 405

import tempfile, os
fd, path = tempfile.mkstemp()
os.close(fd)
from flaskr import create_app
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
resp = client.get('/auth/register/')
assert resp.status_code == 308
assert resp.headers['Location'].endswith('/auth/register')
