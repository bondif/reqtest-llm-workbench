from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# register and login alice
client.post('/auth/register', data={'username': 'alice', 'password': 'alicepass'})
client.post('/auth/login', data={'username': 'alice', 'password': 'alicepass'})
# create post
client.post('/create', data={'title': 'Test', 'body': 'Body'})
# delete own post
r = client.post('/1/delete', follow_redirects=False)
assert r.status_code == 302
assert r.headers['Location'] == '/'

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# register alice and bob
client.post('/auth/register', data={'username': 'alice', 'password': 'alicepass'})
client.post('/auth/login', data={'username': 'alice', 'password': 'alicepass'})
client.post('/create', data={'title': 'Test', 'body': 'Body'})
client.get('/auth/logout')
client.post('/auth/register', data={'username': 'bob', 'password': 'bobpass'})
client.post('/auth/login', data={'username': 'bob', 'password': 'bobpass'})
# attempt to delete alice's post
r = client.post('/1/delete', follow_redirects=False)
assert r.status_code == 403

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# register alice
client.post('/auth/register', data={'username': 'alice', 'password': 'alicepass'})
client.post('/auth/login', data={'username': 'alice', 'password': 'alicepass'})
client.post('/create', data={'title': 'Test', 'body': 'Body'})
client.get('/auth/logout')
# attempt to delete without login
r = client.post('/1/delete', follow_redirects=False)
assert r.status_code == 403
