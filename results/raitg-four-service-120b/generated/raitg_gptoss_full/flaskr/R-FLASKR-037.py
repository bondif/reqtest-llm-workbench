import os, tempfile
from flaskr import create_app, db as flaskr_db
fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    flaskr_db.init_db()
client = app.test_client()
resp = client.get('/')
assert resp.status_code == 200
assert b'No entries yet' in resp.data

import os, tempfile
from flaskr import create_app, db as flaskr_db
fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    flaskr_db.init_db()
client = app.test_client()
# register a user
r = client.post('/auth/register', data={'username': 'u', 'password': 'p'})
assert r.status_code == 302
# login the user
r = client.post('/auth/login', data={'username': 'u', 'password': 'p'})
assert r.status_code == 302
# create a single post
title = 'Boundary Post'
r = client.post('/create', data={'title': title, 'body': 'b'})
assert r.status_code == 302
# fetch index page
resp = client.get('/')
assert resp.status_code == 200
assert title.encode() in resp.data
assert b'No entries yet' not in resp.data

import os, tempfile
from flaskr import create_app, db as flaskr_db
fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    flaskr_db.init_db()
client = app.test_client()
resp = client.post('/')
assert resp.status_code == 405
