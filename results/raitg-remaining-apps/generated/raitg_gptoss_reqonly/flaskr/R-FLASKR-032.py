import tempfile, os
from flaskr import create_app
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# register user
r = client.post('/auth/register', data={'username': 'alice', 'password': 'alice'})
assert r.status_code == 302
# login
r = client.post('/auth/login', data={'username': 'alice', 'password': 'alice'})
assert r.status_code == 302
# create two posts
for i in range(2):
    r = client.post('/post/create', data={'title': f'Title {i}', 'content': f'Content {i}'})
    assert r.status_code == 302
# get index
r = client.get('/')
assert r.status_code == 200
assert b'alice' in r.data

import tempfile, os
from flaskr import create_app
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.post('/')
assert r.status_code == 405

import tempfile, os
from flaskr import create_app
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# register user
r = client.post('/auth/register', data={'username': 'bob', 'password': 'bob'})
assert r.status_code == 302
# login
r = client.post('/auth/login', data={'username': 'bob', 'password': 'bob'})
assert r.status_code == 302
# create single post
r = client.post('/post/create', data={'title': 'Single', 'content': 'Only one'})
assert r.status_code == 302
# get index
r = client.get('/')
assert r.status_code == 200
assert b'bob' in r.data
