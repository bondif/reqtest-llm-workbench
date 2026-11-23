import os, tempfile
from flaskr import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# register and login
client.post('/auth/register', data={'username': 'u', 'password': 'p'})
client.post('/auth/login', data={'username': 'u', 'password': 'p'})
# create a post to obtain its id
resp = client.post('/create', data={'title': 't', 'body': 'b'})
assert resp.status_code == 302
loc = resp.headers['Location']
post_id = loc.strip('/').split('/')[0]
# request update page
r = client.get(f'/{post_id}/update')
assert r.status_code == 200
assert b'Update' in r.data

import os, tempfile
from flaskr import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# attempt update without login
r = client.get('/1/update')
assert r.status_code == 302
assert '/auth/login' in r.headers['Location']

import os, tempfile
from flaskr import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
client.post('/auth/register', data={'username': 'u', 'password': 'p'})
client.post('/auth/login', data={'username': 'u', 'password': 'p'})
# request update for a non‑existent post id (boundary case)
r = client.get('/0/update')
assert r.status_code == 404
