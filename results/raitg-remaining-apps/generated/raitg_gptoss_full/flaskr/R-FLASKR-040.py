import os, tempfile
from flaskr import create_app
from flaskr.db import get_db

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

client.post('/auth/register', data={'username':'u','password':'p'})
client.post('/auth/login', data={'username':'u','password':'p'})
client.post('/create', data={'title':'Original','body':'Body'})

with app.app_context():
    db = get_db()
    row = db.execute('SELECT id FROM post WHERE title = ?', ('Original',)).fetchone()
    post_id = row['id']

r = client.post(f'/{post_id}/update', data={'title':'Updated Title','body':'New Body'})
assert r.status_code == 302
assert r.headers['Location'] == '/'

import os, tempfile
from flaskr import create_app
from flaskr.db import get_db

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

client.post('/auth/register', data={'username':'u','password':'p'})
client.post('/auth/login', data={'username':'u','password':'p'})
client.post('/create', data={'title':'Original','body':'Body'})

with app.app_context():
    db = get_db()
    row = db.execute('SELECT id FROM post WHERE title = ?', ('Original',)).fetchone()
    post_id = row['id']

r = client.post(f'/{post_id}/update', data={'title':'','body':'New Body'})
assert r.status_code == 200
assert b'Title is required.' in r.data

import os, tempfile
from flaskr import create_app
from flaskr.db import get_db

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

client.post('/auth/register', data={'username':'u','password':'p'})
client.post('/auth/login', data={'username':'u','password':'p'})
client.post('/create', data={'title':'Original','body':'Body'})

with app.app_context():
    db = get_db()
    row = db.execute('SELECT id FROM post WHERE title = ?', ('Original',)).fetchone()
    post_id = row['id']

r = client.post(f'/{post_id}/update', data={'title':' ','body':'New Body'})
assert r.status_code == 302
assert r.headers['Location'] == '/'
