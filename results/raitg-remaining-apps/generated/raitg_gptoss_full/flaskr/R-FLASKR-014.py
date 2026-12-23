from flaskr import create_app
import tempfile, os

fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

# register user
r = client.post('/auth/register', data={'username': 'alice', 'password': 'secret'}, follow_redirects=False)
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'

# login
r = client.post('/auth/login', data={'username': 'alice', 'password': 'secret'}, follow_redirects=False)
assert r.status_code == 302
assert r.headers['Location'] == '/'

# create post
r = client.post('/create', data={'title': 'Test', 'body': 'Body'}, follow_redirects=False)
assert r.status_code == 302
assert r.headers['Location'] == '/'

# get post id
from flaskr.db import get_db
with app.app_context():
    db = get_db()
    post = db.execute('SELECT id FROM post WHERE title = ?', ('Test',)).fetchone()
    post_id = post['id']

# delete post
r = client.post(f'/{post_id}/delete', follow_redirects=False)
assert r.status_code == 302
assert r.headers['Location'] == '/'

# verify deletion
with app.app_context():
    db = get_db()
    post = db.execute('SELECT id FROM post WHERE id = ?', (post_id,)).fetchone()
    assert post is None

from flaskr import create_app
import tempfile, os

fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

# attempt delete without login
r = client.post('/1/delete', follow_redirects=False)
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'

from flaskr import create_app
import tempfile, os

fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

# register alice
client.post('/auth/register', data={'username': 'alice', 'password': 'secret'}, follow_redirects=False)
client.post('/auth/login', data={'username': 'alice', 'password': 'secret'}, follow_redirects=False)

# create post
client.post('/create', data={'title': 'Post', 'body': 'Body'}, follow_redirects=False)

# get post id
from flaskr.db import get_db
with app.app_context():
    db = get_db()
    post = db.execute('SELECT id FROM post WHERE title = ?', ('Post',)).fetchone()
    post_id = post['id']

# logout alice
client.get('/auth/logout', follow_redirects=False)

# register bob
client.post('/auth/register', data={'username': 'bob', 'password': 'secret'}, follow_redirects=False)
client.post('/auth/login', data={'username': 'bob', 'password': 'secret'}, follow_redirects=False)

# attempt delete by bob
r = client.post(f'/{post_id}/delete', follow_redirects=False)
assert r.status_code == 403
