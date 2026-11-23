from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# register user
r = client.post('/auth/register', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'
# login
r = client.post('/auth/login', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302
assert r.headers['Location'] == '/'
# create post
r = client.post('/create', data={'title': 'First', 'body': 'Hello'}, follow_redirects=False)
assert r.status_code == 302
assert r.headers['Location'] == '/'
# get index
r = client.get('/')
assert r.status_code == 200
assert b'alice' in r.data

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# get index without any posts
r = client.get('/')
assert r.status_code == 200
# ensure no username appears (no posts means no author name)
assert b'alice' not in r.data
assert b'username' not in r.data

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# register user bob
r = client.post('/auth/register', data={'username': 'bob', 'password': 'pwd'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'
# login bob
r = client.post('/auth/login', data={'username': 'bob', 'password': 'pwd'})
assert r.status_code == 302
assert r.headers['Location'] == '/'
# create first (older) post
r = client.post('/create', data={'title': 'Old', 'body': 'first'}, follow_redirects=False)
assert r.status_code == 302
# create second (newer) post
r = client.post('/create', data={'title': 'New', 'body': 'second'}, follow_redirects=False)
assert r.status_code == 302
# get index
r = client.get('/')
assert r.status_code == 200
content = r.data
assert b'bob' in content
assert content.find(b'New') < content.find(b'Old')
assert content.find(b'New') != -1 and content.find(b'Old') != -1
