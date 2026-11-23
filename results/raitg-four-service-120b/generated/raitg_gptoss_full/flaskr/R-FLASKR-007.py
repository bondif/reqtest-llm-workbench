import tempfile, os
from flaskr import create_app

# setup isolated app with temporary DB
tmp_fd, tmp_path = tempfile.mkstemp()
os.close(tmp_fd)
app = create_app({'TESTING': True, 'DATABASE': tmp_path})
client = app.test_client()

# positive case: GET login page
resp = client.get('/auth/login')
assert resp.status_code == 200
assert b'<form' in resp.data
assert b'name="username"' in resp.data
assert b'name="password"' in resp.data

import tempfile, os
from flaskr import create_app

# setup isolated app with temporary DB
tmp_fd, tmp_path = tempfile.mkstemp()
os.close(tmp_fd)
app = create_app({'TESTING': True, 'DATABASE': tmp_path})
client = app.test_client()

# negative case: DELETE not allowed on login endpoint
resp = client.delete('/auth/login')
assert resp.status_code == 405

import tempfile, os
from flaskr import create_app

# setup isolated app with temporary DB
tmp_fd, tmp_path = tempfile.mkstemp()
os.close(tmp_fd)
app = create_app({'TESTING': True, 'DATABASE': tmp_path})
client = app.test_client()

# boundary case: trailing slash should not match the route
resp = client.get('/auth/login/')
assert resp.status_code == 404
