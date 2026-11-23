import os, tempfile
from flaskr import create_app
from flaskr.db import init_db, get_db

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
with app.app_context():
    init_db()
client = app.test_client()
# register and login
client.post('/auth/register', data={'username': 'alice', 'password': 'secret'})
client.post('/auth/login', data={'username': 'alice', 'password': 'secret'})
# create a post
client.post('/create', data={'title': 't1', 'body': 'b1'})
# fetch the post id
with app.app_context():
    post_id = get_db().execute('SELECT id FROM post WHERE title = ?', ('t1',)).fetchone()['id']
# delete the post
resp = client.post(f'/{post_id}/delete')
assert resp.status_code == 302
assert resp.headers['Location'] == '/'

import os, tempfile
from flaskr import create_app
from flaskr.db import init_db, get_db

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
with app.app_context():
    init_db()
client = app.test_client()
# register and login to create a post
client.post('/auth/register', data={'username': 'bob', 'password': 'secret'})
client.post('/auth/login', data={'username': 'bob', 'password': 'secret'})
client.post('/create', data={'title': 't2', 'body': 'b2'})
# fetch post id
with app.app_context():
    post_id = get_db().execute('SELECT id FROM post WHERE title = ?', ('t2',)).fetchone()['id']
# logout
client.get('/auth/logout')
# attempt delete as anonymous
resp = client.post(f'/{post_id}/delete')
assert resp.status_code == 302
assert resp.headers['Location'] == '/auth/login'

import os, tempfile
from flaskr import create_app
from flaskr.db import init_db

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
with app.app_context():
    init_db()
client = app.test_client()
# register and login
client.post('/auth/register', data={'username': 'carol', 'password': 'secret'})
client.post('/auth/login', data={'username': 'carol', 'password': 'secret'})
# choose a high ID that is guaranteed not to exist
nonexistent_id = 9999
resp = client.post(f'/{nonexistent_id}/delete')
assert resp.status_code == 404
