import os, tempfile, sqlite3
from flaskr import create_app
fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# register and login author
r = client.post('/auth/register', data={'username': 'author', 'password': 'pw'})
assert r.status_code == 302
r = client.post('/auth/login', data={'username': 'author', 'password': 'pw'})
assert r.status_code == 302
# create a post
r = client.post('/create', data={'title': 't', 'body': 'b'})
assert r.status_code == 302
# retrieve post id directly from DB
conn = sqlite3.connect(db_path)
cur = conn.cursor()
cur.execute('SELECT id FROM post ORDER BY id DESC LIMIT 1')
post_id = cur.fetchone()[0]
conn.close()
# request update form
resp = client.get(f'/{post_id}/update')
assert resp.status_code == 200

import os, tempfile, sqlite3
from flaskr import create_app
fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# register both users
assert client.post('/auth/register', data={'username':'author','password':'pw'}).status_code == 302
assert client.post('/auth/register', data={'username':'intruder','password':'pw'}).status_code == 302
# login author and create post
assert client.post('/auth/login', data={'username':'author','password':'pw'}).status_code == 302
assert client.post('/create', data={'title':'t','body':'b'}).status_code == 302
# fetch post id
conn = sqlite3.connect(db_path)
cur = conn.cursor()
cur.execute('SELECT id FROM post ORDER BY id DESC LIMIT 1')
post_id = cur.fetchone()[0]
conn.close()
# logout author
assert client.get('/auth/logout').status_code == 302
# login intruder
assert client.post('/auth/login', data={'username':'intruder','password':'pw'}).status_code == 302
# attempt to access update form
resp = client.get(f'/{post_id}/update')
assert resp.status_code == 403

import os, tempfile
from flaskr import create_app
fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# register and login author
assert client.post('/auth/register', data={'username':'author','password':'pw'}).status_code == 302
assert client.post('/auth/login', data={'username':'author','password':'pw'}).status_code == 302
# request update form for non‑existent id 0
resp = client.get('/0/update')
assert resp.status_code == 404
