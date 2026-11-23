import os, tempfile
from flask import g
from flaskr import create_app
from flaskr import db as flaskr_db

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    flaskr_db.init_db()
client = app.test_client()
# register user
r = client.post('/auth/register', data={'username': 'u', 'password': 'p'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'
# login user
r = client.post('/auth/login', data={'username': 'u', 'password': 'p'})
assert r.status_code == 302
assert r.headers['Location'] == '/'
# request index (uses DB)
r = client.get('/')
assert r.status_code == 200
assert b'<!DOCTYPE html>' in r.data
# after request, DB connection must be closed
with app.app_context():
    assert 'db' not in g

import os, tempfile
from flask import g
from flaskr import create_app
from flaskr import db as flaskr_db

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    flaskr_db.init_db()
client = app.test_client()
# register and login
client.post('/auth/register', data={'username': 'u', 'password': 'p'})
client.post('/auth/login', data={'username': 'u', 'password': 'p'})
# request update for non‑existent post
r = client.get('/1/update')
assert r.status_code == 404
# DB must be closed despite the error
with app.app_context():
    assert 'db' not in g

import os, tempfile
from flask import g
from flaskr import create_app
from flaskr import db as flaskr_db

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    flaskr_db.init_db()
client = app.test_client()
# register and login
client.post('/auth/register', data={'username': 'u', 'password': 'p'})
client.post('/auth/login', data={'username': 'u', 'password': 'p'})
# create a post (valid minimal data)
r = client.post('/create', data={'title': 't', 'body': 'b'}, follow_redirects=False)
assert r.status_code == 302
assert r.headers['Location'] == '/'
# DB must be closed after POST
with app.app_context():
    assert 'db' not in g
# fetch index to confirm post exists
r = client.get('/')
assert r.status_code == 200
assert b't' in r.data
# DB must be closed after GET
with app.app_context():
    assert 'db' not in g
