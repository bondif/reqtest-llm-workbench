import tempfile, os
from flaskr import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# register the user
r = client.post('/auth/register', data={'username': 'CaseUser', 'password': 'Pass123'})
assert r.status_code == 302
# login with exact case
r = client.post('/auth/login', data={'username': 'CaseUser', 'password': 'Pass123'})
assert r.status_code == 302

import tempfile, os
from flaskr import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# register the user
r = client.post('/auth/register', data={'username': 'CaseUser', 'password': 'Pass123'})
assert r.status_code == 302
# login with wrong case
r = client.post('/auth/login', data={'username': 'caseuser', 'password': 'Pass123'})
assert r.status_code == 400

import tempfile, os
from flaskr import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# register single‑character user
r = client.post('/auth/register', data={'username': 'x', 'password': 'p'})
assert r.status_code == 302
# login with exact case
r = client.post('/auth/login', data={'username': 'x', 'password': 'p'})
assert r.status_code == 302
# login with different case
r = client.post('/auth/login', data={'username': 'X', 'password': 'p'})
assert r.status_code == 400
