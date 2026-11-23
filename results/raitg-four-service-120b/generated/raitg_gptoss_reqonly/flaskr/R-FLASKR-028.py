from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# register a new user
r = client.post('/auth/register', data={'username': 'u1', 'password': 'p1'})
assert r.status_code == 302
# login with the same credentials
r = client.post('/auth/login', data={'username': 'u1', 'password': 'p1'})
assert r.status_code == 302
# capture user_id from session after login
with client.session_transaction() as sess:
    uid = sess.get('user_id')
assert isinstance(uid, int) and uid > 0
# perform a second request (home page)
r = client.get('/')
assert r.status_code == 200
# verify session still holds the same user_id
with client.session_transaction() as sess:
    assert sess.get('user_id') == uid

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# create a user
client.post('/auth/register', data={'username': 'u2', 'password': 'p2'})
# attempt login with incorrect password
r = client.post('/auth/login', data={'username': 'u2', 'password': 'wrong'})
assert r.status_code == 200
assert b'Invalid username or password' in r.data
# session must not contain user_id
with client.session_transaction() as sess:
    assert 'user_id' not in sess

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# register and login
client.post('/auth/register', data={'username': 'u3', 'password': 'p3'})
client.post('/auth/login', data={'username': 'u3', 'password': 'p3'})
with client.session_transaction() as sess:
    uid = sess.get('user_id')
assert isinstance(uid, int) and uid > 0
# logout
r = client.get('/auth/logout')
assert r.status_code == 302
with client.session_transaction() as sess:
    assert 'user_id' not in sess
# request after logout should not recreate session entry
r = client.get('/')
assert r.status_code == 200
with client.session_transaction() as sess:
    assert 'user_id' not in sess
