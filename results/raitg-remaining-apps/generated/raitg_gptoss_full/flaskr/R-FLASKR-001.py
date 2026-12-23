import os, tempfile
from flaskr import create_app, db

fd, path = tempfile.mkstemp()
os.close(fd)

app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

with app.app_context():
    db.init_db()

r = client.post('/auth/register', data={'username': 'u1', 'password': 'p1'}, follow_redirects=True)
assert r.status_code == 200

r = client.post('/auth/login', data={'username': 'u1', 'password': 'p1'}, follow_redirects=True)
assert r.status_code == 200

r = client.post('/blog/create', data={'title': 'Post One', 'body': 'Body1'}, follow_redirects=True)
assert r.status_code == 200

r = client.post('/blog/create', data={'title': 'Post Two', 'body': 'Body2'}, follow_redirects=True)
assert r.status_code == 200

r = client.get('/', follow_redirects=True)
assert r.status_code == 200
data = r.data.decode('utf-8')
assert 'Post One' in data
assert 'Post Two' in data
assert data.index('Post One') < data.index('Post Two')

import os, tempfile
from flaskr import create_app, db

fd, path = tempfile.mkstemp()
os.close(fd)

app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

with app.app_context():
    db.init_db()

client.post('/auth/register', data={'username': 'u2', 'password': 'p2'}, follow_redirects=True)
client.post('/auth/login', data={'username': 'u2', 'password': 'p2'}, follow_redirects=True)

client.post('/blog/create', data={'title': 'Temp Post', 'body': 'Temp'}, follow_redirects=True)

with app.app_context():
    cur = db.get_db().execute('SELECT id FROM post WHERE title = ?', ('Temp Post',))
    post_id = cur.fetchone()['id']
client.post(f'/blog/{post_id}/delete', follow_redirects=True)

r = client.get('/', follow_redirects=True)
assert r.status_code == 200
data = r.data.decode('utf-8')
assert 'Temp Post' not in data

import os, tempfile
from flaskr import create_app, db

fd, path = tempfile.mkstemp()
os.close(fd)

app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

with app.app_context():
    db.init_db()

client.post('/auth/register', data={'username': 'u3', 'password': 'p3'}, follow_redirects=True)
client.post('/auth/login', data={'username': 'u3', 'password': 'p3'}, follow_redirects=True)

client.post('/blog/create', data={'title': 'Boundary Post', 'body': 'Boundary'}, follow_redirects=True)

r = client.get('/', follow_redirects=True)
assert r.status_code == 200
data = r.data.decode('utf-8')
assert 'Boundary Post' in data
assert data.count('Boundary Post') == 1
