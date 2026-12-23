from flaskr import create_app
import tempfile, os
from flaskr import db

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

with app.app_context():
    db.init_db()

# register user
r = client.post('/auth/register', data={'username': 'alice', 'password': 'secret'}, follow_redirects=True)
assert r.status_code == 200

# login
r = client.post('/auth/login', data={'username': 'alice', 'password': 'secret'}, follow_redirects=True)
assert r.status_code == 200

# create post
r = client.post('/blog/create', data={'title': 'Hello', 'body': 'World'}, follow_redirects=True)
assert r.status_code == 200

# get index
r = client.get('/')
assert r.status_code == 200
assert b'Hello' in r.data
assert b'alice' in r.data

from flaskr import create_app
import tempfile, os
from flaskr import db

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

with app.app_context():
    db.init_db()

# register user
r = client.post('/auth/register', data={'username': 'bob', 'password': 'secret'}, follow_redirects=True)
assert r.status_code == 200

# login
r = client.post('/auth/login', data={'username': 'bob', 'password': 'secret'}, follow_redirects=True)
assert r.status_code == 200

# attempt to delete non-existent post
r = client.post('/9999/delete', follow_redirects=True)
assert r.status_code == 404

from flaskr import create_app
import tempfile, os
from flaskr import db

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

with app.app_context():
    db.init_db()

# register user
r = client.post('/auth/register', data={'username': 'carol', 'password': 'secret'}, follow_redirects=True)
assert r.status_code == 200

# login
r = client.post('/auth/login', data={'username': 'carol', 'password': 'secret'}, follow_redirects=True)
assert r.status_code == 200

# get index without posts
r = client.get('/')
assert r.status_code == 200
assert b'Hello' not in r.data
assert b'carol' not in r.data
