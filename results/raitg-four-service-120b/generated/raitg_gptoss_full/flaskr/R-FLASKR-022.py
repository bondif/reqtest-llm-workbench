from flaskr import create_app
import tempfile, os

db_fd, db_path = tempfile.mkstemp()
os.close(db_fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

# register and login
client.post('/auth/register', data={'username': 'u', 'password': 'p'})
client.post('/auth/login', data={'username': 'u', 'password': 'p'})

# create a post (id will be 1)
client.post('/create', data={'title': 't', 'body': 'b'})

# positive GET update
resp = client.get('/1/update')
assert resp.status_code == 200

# positive POST delete
resp = client.post('/1/delete')
assert resp.status_code == 302
assert resp.headers['Location'] == '/'

from flaskr import create_app
import tempfile, os

db_fd, db_path = tempfile.mkstemp()
os.close(db_fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

# register and login
client.post('/auth/register', data={'username': 'u', 'password': 'p'})
client.post('/auth/login', data={'username': 'u', 'password': 'p'})

# unknown id 999 should 404 on update GET
resp = client.get('/999/update')
assert resp.status_code == 404

# unknown id 999 should 404 on delete POST
resp = client.post('/999/delete')
assert resp.status_code == 404

from flaskr import create_app
import tempfile, os

db_fd, db_path = tempfile.mkstemp()
os.close(db_fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

# register and login
client.post('/auth/register', data={'username': 'u', 'password': 'p'})
client.post('/auth/login', data={'username': 'u', 'password': 'p'})

# boundary id 0 should 404 on update GET
resp = client.get('/0/update')
assert resp.status_code == 404

# boundary id 0 should 404 on delete POST
resp = client.post('/0/delete')
assert resp.status_code == 404
