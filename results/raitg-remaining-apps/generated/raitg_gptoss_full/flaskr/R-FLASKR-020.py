from flaskr import create_app, db
import tempfile, os

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
db.init_db()

# register user alice
r = client.post('/auth/register', data={'username': 'alice', 'password': 'alicepass'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'

# login alice
r = client.post('/auth/login', data={'username': 'alice', 'password': 'alicepass'})
assert r.status_code == 302
assert r.headers['Location'] == '/'

# create post
r = client.post('/create', data={'title': 'Test Post', 'body': 'Body'})
assert r.status_code == 302
assert r.headers['Location'] == '/'

# delete post id 1
r = client.post('/1/delete')
assert r.status_code == 302
assert r.headers['Location'] == '/'

# verify post removed
r = client.get('/')
assert b'Test Post' not in r.data

from flaskr import create_app, db
import tempfile, os

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
db.init_db()

# register alice
client.post('/auth/register', data={'username': 'alice', 'password': 'alicepass'})
client.post('/auth/login', data={'username': 'alice', 'password': 'alicepass'})

# create post
client.post('/create', data={'title': 'Alice Post', 'body': 'Body'})

# logout alice
client.get('/auth/logout')

# register bob
client.post('/auth/register', data={'username': 'bob', 'password': 'bobpass'})
client.post('/auth/login', data={'username': 'bob', 'password': 'bobpass'})

# attempt delete post id 1
r = client.post('/1/delete')
assert r.status_code == 403

# verify post still exists
r = client.get('/')
assert b'Alice Post' in r.data

from flaskr import create_app, db
import tempfile, os

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
db.init_db()

# register alice
client.post('/auth/register', data={'username': 'alice', 'password': 'alicepass'})
client.post('/auth/login', data={'username': 'alice', 'password': 'alicepass'})

# create first post
client.post('/create', data={'title': 'First Post', 'body': 'Body1'})
# create second post
client.post('/create', data={'title': 'Second Post', 'body': 'Body2'})

# delete first post id 1
r = client.post('/1/delete')
assert r.status_code == 302
assert r.headers['Location'] == '/'

# verify first post removed, second remains
r = client.get('/')
assert b'First Post' not in r.data
assert b'Second Post' in r.data
