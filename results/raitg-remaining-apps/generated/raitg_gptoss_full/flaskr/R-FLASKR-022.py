from flaskr import create_app
import tempfile, os
from flaskr.db import get_db

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

# register user
client.post('/auth/register', data={'username': 'u1', 'password': 'p1'})
# login user
client.post('/auth/login', data={'username': 'u1', 'password': 'p1'})
# create a post
client.post('/blog/create', data={'title': 't1', 'body': 'b1'})
# get post id from database
with app.app_context():
    db = get_db()
    post_id = db.execute('SELECT id FROM post ORDER BY id DESC LIMIT 1').fetchone()['id']
# GET update
r = client.get(f'/{post_id}/update')
assert r.status_code == 200
# POST update
r = client.post(f'/{post_id}/update', data={'title': 't2', 'body': 'b2'})
assert r.status_code == 302
assert r.headers['Location'] == '/blog/index'

from flaskr import create_app
import tempfile, os

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# register user
client.post('/auth/register', data={'username': 'u2', 'password': 'p2'})
# login user
client.post('/auth/login', data={'username': 'u2', 'password': 'p2'})
# unknown id
unknown_id = 9999
r = client.get(f'/{unknown_id}/update')
assert r.status_code == 404
r = client.post(f'/{unknown_id}/delete')
assert r.status_code == 404

from flaskr import create_app
import tempfile, os

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# register user
client.post('/auth/register', data={'username': 'u3', 'password': 'p3'})
# login user
client.post('/auth/login', data={'username': 'u3', 'password': 'p3'})
# boundary id 0
boundary_id = 0
r = client.get(f'/{boundary_id}/update')
assert r.status_code == 404
r = client.post(f'/{boundary_id}/delete')
assert r.status_code == 404
