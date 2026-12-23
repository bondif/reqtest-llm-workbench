from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# register user
r = client.post('/auth/register', data={'username': 'user1', 'password': 'pass1'})
assert r.status_code == 302
# login with correct credentials
r = client.post('/auth/login', data={'username': 'user1', 'password': 'pass1'})
assert r.status_code == 302
assert r.headers['Location'] == '/'

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# register user
r = client.post('/auth/register', data={'username': 'user2', 'password': 'pass2'})
assert r.status_code == 302
# login with wrong password
r = client.post('/auth/login', data={'username': 'user2', 'password': 'wrong'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# register user
r = client.post('/auth/register', data={'username': 'user3', 'password': 'pass3'})
assert r.status_code == 302
# login with wrong case
r = client.post('/auth/login', data={'username': 'User3', 'password': 'pass3'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'
