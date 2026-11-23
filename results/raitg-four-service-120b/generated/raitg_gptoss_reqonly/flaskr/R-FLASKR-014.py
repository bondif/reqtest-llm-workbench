import tempfile, os
from flaskr import create_app, db
app = create_app({'TESTING': True, 'DATABASE': tempfile.NamedTemporaryFile(delete=False).name})
client = app.test_client()
client.post('/auth/register', data={'username': 'u', 'password': 'p'})
client.post('/auth/login', data={'username': 'u', 'password': 'p'})
client.post('/create', data={'title': 't', 'body': 'b'})
conn = db.get_db()
post_id = conn.execute('SELECT id FROM post WHERE title = ?', ('t',)).fetchone()['id']
resp = client.post(f'/{post_id}/delete')
assert resp.status_code == 302
assert resp.headers['Location'] == '/'

import tempfile, os
from flaskr import create_app
app = create_app({'TESTING': True, 'DATABASE': tempfile.NamedTemporaryFile(delete=False).name})
client = app.test_client()
resp = client.post('/1/delete')
assert resp.status_code == 302
assert resp.headers['Location'] == '/auth/login'

import tempfile, os
from flaskr import create_app, db
app = create_app({'TESTING': True, 'DATABASE': tempfile.NamedTemporaryFile(delete=False).name})
client = app.test_client()
client.post('/auth/register', data={'username': 'u', 'password': 'p'})
client.post('/auth/login', data={'username': 'u', 'password': 'p'})
resp = client.post('/9999/delete')
assert resp.status_code == 404
