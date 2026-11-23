import tempfile, os
from flaskr import create_app
fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# register user alice
r = client.post('/auth/register', data={'username':'alice','password':'secret'})
assert r.status_code == 302
# login as alice
r = client.post('/auth/login', data={'username':'alice','password':'secret'})
assert r.status_code == 302
# create a post
r = client.post('/create', data={'title':'Hello','body':'World'})
assert r.status_code == 302
# fetch index page
r = client.get('/')
assert r.status_code == 200
assert b'alice' in r.data
os.unlink(path)

import tempfile, os
from flaskr import create_app
fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# POST to index should be disallowed
r = client.post('/')
assert r.status_code == 405
os.unlink(path)

import tempfile, os
from flaskr import create_app
fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# register user with 1‑char username
r = client.post('/auth/register', data={'username':'b','password':'secret'})
assert r.status_code == 302
# login as 'b'
r = client.post('/auth/login', data={'username':'b','password':'secret'})
assert r.status_code == 302
# create a post
r = client.post('/create', data={'title':'Edge','body':'Case'})
assert r.status_code == 302
# fetch index page
r = client.get('/')
assert r.status_code == 200
assert b'b' in r.data
os.unlink(path)
