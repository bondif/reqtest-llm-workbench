from flaskr import create_app
import tempfile, os
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# register user
r = client.post('/auth/register', data={'username':'u1','password':'p1'})
assert r.status_code == 302
# login user
r = client.post('/auth/login', data={'username':'u1','password':'p1'}, follow_redirects=False)
assert r.status_code == 302
cookie = r.headers.get('Set-Cookie')
assert cookie is not None
assert 'session=' in cookie
assert 'HttpOnly' in cookie

from flaskr import create_app
import tempfile, os
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# register user
r = client.post('/auth/register', data={'username':'u2','password':'p2'})
assert r.status_code == 302
# login with wrong password
r = client.post('/auth/login', data={'username':'u2','password':'wrong'}, follow_redirects=True)
assert r.status_code == 200
assert b'Incorrect password.' in r.data
assert r.headers.get('Set-Cookie') is None

from flaskr import create_app
import tempfile, os
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# register and login
client.post('/auth/register', data={'username':'u3','password':'p3'})
r = client.post('/auth/login', data={'username':'u3','password':'p3'}, follow_redirects=False)
assert r.status_code == 302
login_cookie = r.headers.get('Set-Cookie')
assert login_cookie is not None and 'HttpOnly' in login_cookie
# logout
r = client.get('/auth/logout', follow_redirects=False)
assert r.status_code == 302
logout_cookie = r.headers.get('Set-Cookie')
assert logout_cookie is not None
# cookie should be cleared (empty value) and still HttpOnly
assert ('session=;' in logout_cookie) or ('session=; ' in logout_cookie)
assert 'HttpOnly' in logout_cookie
