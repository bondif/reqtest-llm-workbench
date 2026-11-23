import tempfile, os
from flaskr import create_app
app = create_app({'TESTING': True, 'DATABASE': tempfile.NamedTemporaryFile(delete=False).name})
client = app.test_client()
# register user
r = client.post('/auth/register', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302
# login user
r = client.post('/auth/login', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302
# request index page, logout link appears only when g.user is set
r = client.get('/')
assert r.status_code == 200
assert b'Log out' in r.data

import tempfile, os
from flaskr import create_app
app = create_app({'TESTING': True, 'DATABASE': tempfile.NamedTemporaryFile(delete=False).name})
client = app.test_client()
# no login performed
r = client.get('/')
assert r.status_code == 200
assert b'Log out' not in r.data

import tempfile, os, sqlite3
from flaskr import create_app
app = create_app({'TESTING': True, 'DATABASE': tempfile.NamedTemporaryFile(delete=False).name})
client = app.test_client()
# register
r = client.post('/auth/register', data={'username': 'bob', 'password': 'secret'})
assert r.status_code == 302
# login
r = client.post('/auth/login', data={'username': 'bob', 'password': 'secret'})
assert r.status_code == 302
# obtain user id from DB
conn = sqlite3.connect(app.config['DATABASE'])
cur = conn.cursor()
cur.execute('SELECT id FROM "user" WHERE username = ?', ('bob',))
row = cur.fetchone()
assert row is not None
user_id = row[0]
# delete the user row (boundary condition: session points to non‑existent user)
cur.execute('DELETE FROM "user" WHERE id = ?', (user_id,))
conn.commit()
conn.close()
# request index, logout link should be absent
r = client.get('/')
assert r.status_code == 200
assert b'Log out' not in r.data
