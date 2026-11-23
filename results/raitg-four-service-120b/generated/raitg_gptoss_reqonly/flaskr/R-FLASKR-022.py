from flaskr import create_app
import tempfile, os, sqlite3
fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# register and login a user
client.post('/auth/register', data={'username': 'u', 'password': 'p'})
client.post('/auth/login', data={'username': 'u', 'password': 'p'})
# create a post
client.post('/create', data={'title': 't', 'body': 'b'})
# fetch the newly created post id
conn = sqlite3.connect(db_path)
post_id = conn.execute('SELECT id FROM post ORDER BY id DESC LIMIT 1').fetchone()[0]
conn.close()
# GET update page should succeed
resp = client.get(f'/{post_id}/update')
assert resp.status_code == 200
# POST delete should redirect (302)
resp2 = client.post(f'/{post_id}/delete')
assert resp2.status_code == 302

from flaskr import create_app
import tempfile, os
fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# use a clearly non‑existent id
unknown_id = 99999
resp = client.get(f'/{unknown_id}/update')
assert resp.status_code == 404
resp2 = client.post(f'/{unknown_id}/delete')
assert resp2.status_code == 404

from flaskr import create_app
import tempfile, os, sqlite3
fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
client.post('/auth/register', data={'username': 'b', 'password': 'b'})
client.post('/auth/login', data={'username': 'b', 'password': 'b'})
client.post('/create', data={'title': 't', 'body': 'b'})
conn = sqlite3.connect(db_path)
last_id = conn.execute('SELECT id FROM post ORDER BY id DESC LIMIT 1').fetchone()[0]
conn.close()
boundary_id = last_id + 1
resp = client.get(f'/{boundary_id}/update')
assert resp.status_code == 404
