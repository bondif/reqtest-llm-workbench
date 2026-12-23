from flaskr import create_app
import tempfile, os, sqlite3
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# register
client.post('/auth/register', data={'username':'alice','password':'secret'})
# login
client.post('/auth/login', data={'username':'alice','password':'secret'})
# create post
client.post('/create', data={'title':'First','body':'Hello'})
# get id
conn = sqlite3.connect(path)
cur = conn.cursor()
cur.execute('SELECT id FROM posts ORDER BY id DESC LIMIT 1')
post_id = cur.fetchone()[0]
# update
r = client.post(f'/{post_id}/update', data={'title':'Updated','body':'New body'})
assert r.status_code == 302
assert r.headers['Location'] == '/'
# verify db
cur.execute('SELECT title, body FROM posts WHERE id=?', (post_id,))
row = cur.fetchone()
assert row[0] == 'Updated'
assert row[1] == 'New body'

from flaskr import create_app
import tempfile, os, sqlite3
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# register
client.post('/auth/register', data={'username':'bob','password':'secret'})
# login
client.post('/auth/login', data={'username':'bob','password':'secret'})
# create post
client.post('/create', data={'title':'Second','body':'World'})
# get id
conn = sqlite3.connect(path)
cur = conn.cursor()
cur.execute('SELECT id FROM posts ORDER BY id DESC LIMIT 1')
post_id = cur.fetchone()[0]
# attempt update with empty title
r = client.post(f'/{post_id}/update', data={'title':'','body':'New body'})
assert r.status_code == 200
assert b'Title is required.' in r.data

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# register
client.post('/auth/register', data={'username':'carol','password':'secret'})
# login
client.post('/auth/login', data={'username':'carol','password':'secret'})
# attempt update on non-existent id
r = client.post('/9999/update', data={'title':'X','body':'Y'})
assert r.status_code == 404
