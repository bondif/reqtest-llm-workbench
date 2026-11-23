import os, tempfile
from flaskr import create_app, db as flaskr_db
fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    flaskr_db.init_db()
client = app.test_client()
client.post('/auth/register', data={'username':'author','password':'pw'})
client.post('/auth/login', data={'username':'author','password':'pw'})
client.post('/create', data={'title':'t','body':'b'})
with app.app_context():
    pid = flaskr_db.get_db().execute('SELECT id FROM post WHERE title=?', ('t',)).fetchone()['id']
resp = client.get(f'/{pid}/update')
assert resp.status_code == 200

import os, tempfile
from flaskr import create_app, db as flaskr_db
fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    flaskr_db.init_db()
client = app.test_client()
client.post('/auth/register', data={'username':'author','password':'pw'})
client.post('/auth/register', data={'username':'other','password':'pw'})
client.post('/auth/login', data={'username':'author','password':'pw'})
client.post('/create', data={'title':'t','body':'b'})
with app.app_context():
    pid = flaskr_db.get_db().execute('SELECT id FROM post WHERE title=?', ('t',)).fetchone()['id']
client.get('/auth/logout')
client.post('/auth/login', data={'username':'other','password':'pw'})
resp = client.get(f'/{pid}/update')
assert resp.status_code == 403

import os, tempfile
from flaskr import create_app, db as flaskr_db
fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    flaskr_db.init_db()
client = app.test_client()
client.post('/auth/register', data={'username':'author','password':'pw'})
client.post('/auth/login', data={'username':'author','password':'pw'})
client.post('/create', data={'title':'t','body':'b'})
resp = client.get('/9999/update')
assert resp.status_code == 404
