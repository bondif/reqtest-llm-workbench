from flaskr import create_app
import tempfile, os
from flaskr.db import get_db, init_db
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    init_db()
client = app.test_client()
# register and login user
client.post('/auth/register', data={'username':'alice','password':'alice'})
client.post('/auth/login', data={'username':'alice','password':'alice'})
# create post
client.post('/create', data={'title':'Test','body':'Body'})
with app.app_context():
    db = get_db()
    post = db.execute('SELECT id FROM post').fetchone()
    post_id = post['id']
# GET update form
r = client.get(f'/{post_id}/update')
assert r.status_code == 200

from flaskr import create_app
import tempfile, os
from flaskr.db import get_db, init_db
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    init_db()
client = app.test_client()
# register author
client.post('/auth/register', data={'username':'alice','password':'alice'})
client.post('/auth/login', data={'username':'alice','password':'alice'})
client.post('/create', data={'title':'Test','body':'Body'})
with app.app_context():
    db = get_db()
    post = db.execute('SELECT id FROM post').fetchone()
    post_id = post['id']
# logout
client.get('/auth/logout')
# register other user
client.post('/auth/register', data={'username':'bob','password':'bob'})
client.post('/auth/login', data={'username':'bob','password':'bob'})
# GET update form
r = client.get(f'/{post_id}/update')
assert r.status_code == 403

from flaskr import create_app
import tempfile, os
from flaskr.db import get_db, init_db
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    init_db()
client = app.test_client()
# register and login user
client.post('/auth/register', data={'username':'alice','password':'alice'})
client.post('/auth/login', data={'username':'alice','password':'alice'})
# create post
client.post('/create', data={'title':'Test','body':'Body'})
with app.app_context():
    db = get_db()
    post = db.execute('SELECT id FROM post').fetchone()
    post_id = post['id']
# GET update form with id 0
r = client.get('/0/update')
assert r.status_code == 404
