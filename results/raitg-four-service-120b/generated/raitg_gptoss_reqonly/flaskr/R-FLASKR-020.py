from flaskr import create_app
import tempfile, os, sqlite3
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# register and login author
client.post('/auth/register', data={'username': 'author', 'password': 'pass'})
client.post('/auth/login', data={'username': 'author', 'password': 'pass'})
# create a post
client.post('/create', data={'title': 't', 'body': 'b'})
# fetch the post id
conn = sqlite3.connect(db_path)
post_id = conn.execute('SELECT id FROM post ORDER BY id DESC LIMIT 1').fetchone()[0]
conn.close()
# attempt delete as author
resp = client.post(f'/{post_id}/delete')
assert resp.status_code == 302

from flaskr import create_app
import tempfile, os, sqlite3
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# author registers and creates a post
client.post('/auth/register', data={'username': 'author', 'password': 'pass'})
client.post('/auth/login', data={'username': 'author', 'password': 'pass'})
client.post('/create', data={'title': 't', 'body': 'b'})
conn = sqlite3.connect(db_path)
post_id = conn.execute('SELECT id FROM post ORDER BY id DESC LIMIT 1').fetchone()[0]
conn.close()
# start a fresh client for the non‑author
client = app.test_client()
client.post('/auth/register', data={'username': 'other', 'password': 'pass'})
client.post('/auth/login', data={'username': 'other', 'password': 'pass'})
# attempt delete as non‑author
resp = client.post(f'/{post_id}/delete')
assert resp.status_code == 403

from flaskr import create_app
import tempfile, os, sqlite3
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
client.post('/auth/register', data={'username': 'author', 'password': 'pass'})
client.post('/auth/login', data={'username': 'author', 'password': 'pass'})
client.post('/create', data={'title': 't', 'body': 'b'})
conn = sqlite3.connect(db_path)
post_id = conn.execute('SELECT id FROM post ORDER BY id ASC LIMIT 1').fetchone()[0]
conn.close()
assert post_id == 1
resp = client.post(f'/{post_id}/delete')
assert resp.status_code == 302
