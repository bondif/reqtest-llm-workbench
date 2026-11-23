from app import create_app, get_db
import tempfile, os

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

# register user
r = client.post('/auth/register', data={'username': 'u', 'password': 'p'})
assert r.status_code == 302

# login user
r = client.post('/auth/login', data={'username': 'u', 'password': 'p'})
assert r.status_code == 302

# create a post
r = client.post('/create', data={'title': 't', 'body': 'b'})
assert r.status_code == 302

# fetch post id
with app.app_context():
    post = get_db().execute('SELECT id FROM post WHERE title = ?', ('t',)).fetchone()
    pid = post['id']

# delete via POST
r = client.post(f'/{pid}/delete')
assert r.status_code == 302
assert r.headers['Location'] == '/'

# verify deletion
with app.app_context():
    exists = get_db().execute('SELECT 1 FROM post WHERE id = ?', (pid,)).fetchone()
    assert exists is None

from app import create_app, get_db
import tempfile, os

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

# register and login
client.post('/auth/register', data={'username': 'u', 'password': 'p'})
client.post('/auth/login', data={'username': 'u', 'password': 'p'})

# create a post
client.post('/create', data={'title': 't', 'body': 'b'})

# get post id
with app.app_context():
    pid = get_db().execute('SELECT id FROM post WHERE title = ?', ('t',)).fetchone()['id']

# attempt GET on delete endpoint
r = client.get(f'/{pid}/delete')
assert r.status_code == 405

from app import create_app
import tempfile, os

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

# register and login
client.post('/auth/register', data={'username': 'u', 'password': 'p'})
client.post('/auth/login', data={'username': 'u', 'password': 'p'})

# use a large id that does not exist
r = client.get('/999999/delete')
assert r.status_code == 405
