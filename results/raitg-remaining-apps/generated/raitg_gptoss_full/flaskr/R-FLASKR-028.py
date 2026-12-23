from flaskr import create_app, db
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
with app.app_context():
    db.init_db()
client.post('/auth/register', data={'username':'u1','password':'p1'}, follow_redirects=True)
client.post('/auth/login', data={'username':'u1','password':'p1'}, follow_redirects=True)
r = client.get('/blog/create')
assert r.status_code == 200

from flaskr import create_app, db
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
with app.app_context():
    db.init_db()
client.post('/auth/register', data={'username':'u2','password':'p2'}, follow_redirects=True)
client.post('/auth/login', data={'username':'u2','password':'p2'}, follow_redirects=True)
client.get('/auth/logout', follow_redirects=True)
r = client.get('/blog/create')
assert r.status_code == 302
assert r.headers['Location'].endswith('/auth/login')

from flaskr import create_app, db
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
with app.app_context():
    db.init_db()
client.post('/auth/register', data={'username':'u3','password':'p3'}, follow_redirects=True)
client.post('/auth/login', data={'username':'u3','password':'p3'}, follow_redirects=True)
r = client.get('/')
assert r.status_code == 200
r = client.get('/blog/create')
assert r.status_code == 200
