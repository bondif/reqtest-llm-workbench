import tempfile, os
from flaskr import create_app
import sqlite3

fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    from flaskr.db import init_db
    init_db()
client = app.test_client()

orig_close = sqlite3.Connection.close
calls = []

def close_wrapper(self):
    calls.append(self)
    orig_close(self)

sqlite3.Connection.close = close_wrapper

try:
    r = client.post('/auth/register', data={'username':'u','password':'p'})
    assert r.status_code == 302
    assert r.headers['Location'] == '/auth/login'
    assert len(calls) == 1
finally:
    sqlite3.Connection.close = orig_close

import tempfile, os
from flaskr import create_app
import sqlite3

fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

orig_close = sqlite3.Connection.close
calls = []

def close_wrapper(self):
    calls.append(self)
    orig_close(self)

sqlite3.Connection.close = close_wrapper

try:
    r = client.get('/hello')
    assert r.status_code == 200
    assert len(calls) == 0
finally:
    sqlite3.Connection.close = orig_close

import tempfile, os
from flaskr import create_app
import sqlite3

fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    from flaskr.db import init_db
    init_db()
client = app.test_client()

# register user
client.post('/auth/register', data={'username':'u','password':'p'})
# login
client.post('/auth/login', data={'username':'u','password':'p'})

orig_close = sqlite3.Connection.close
calls = []

def close_wrapper(self):
    calls.append(self)
    orig_close(self)

sqlite3.Connection.close = close_wrapper

try:
    r = client.post('/blog/1/update', data={'title':'t','body':'b'})
    assert r.status_code == 404
    assert len(calls) == 1
finally:
    sqlite3.Connection.close = orig_close
