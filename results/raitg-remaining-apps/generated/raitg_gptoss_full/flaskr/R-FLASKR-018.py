from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
from flaskr import db
with app.app_context():
    db.init_db()
# register
client.post('/auth/register', data={'username': 'u1', 'password': 'p1'})
# login
client.post('/auth/login', data={'username': 'u1', 'password': 'p1'})
# create post
client.post('/create', data={'title': 'Old', 'body': 'Body'})
# update post
r = client.post('/1/update', data={'title': 'New', 'body': 'NewBody'}, follow_redirects=False)
assert r.status_code == 302
assert r.headers['Location'] == '/'
# verify updated
r = client.get('/')
assert b'New' in r.data
assert b'NewBody' in r.data

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
from flaskr import db
with app.app_context():
    db.init_db()
# register
client.post('/auth/register', data={'username': 'u2', 'password': 'p2'})
# login
client.post('/auth/login', data={'username': 'u2', 'password': 'p2'})
# create post
client.post('/create', data={'title': 'Title', 'body': 'Body'})
# update without title
r = client.post('/1/update', data={'body': 'NewBody'}, follow_redirects=True)
assert r.status_code == 200
assert b'Title is required.' in r.data

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
from flaskr import db
with app.app_context():
    db.init_db()
# register
client.post('/auth/register', data={'username': 'u3', 'password': 'p3'})
# login
client.post('/auth/login', data={'username': 'u3', 'password': 'p3'})
# create post
client.post('/create', data={'title': 'Old', 'body': 'Body'})
# update with minimal title
r = client.post('/1/update', data={'title': 'a', 'body': 'NewBody'}, follow_redirects=False)
assert r.status_code == 302
assert r.headers['Location'] == '/'
# verify updated
r = client.get('/')
assert b'a' in r.data
assert b'NewBody' in r.data
