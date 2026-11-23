import tempfile, os
from flaskr import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
resp = client.get('/auth/login')
assert resp.status_code == 200
assert b'<form' in resp.data
assert b'name="username"' in resp.data
assert b'name="password"' in resp.data

import tempfile, os
from flaskr import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
resp = client.get('/auth/logi')
assert resp.status_code == 404

import re, tempfile, os
from flaskr import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
resp = client.get('/auth/login')
assert resp.status_code == 200
forms = re.findall(b'<form[^>]*>', resp.data)
assert len(forms) == 1
