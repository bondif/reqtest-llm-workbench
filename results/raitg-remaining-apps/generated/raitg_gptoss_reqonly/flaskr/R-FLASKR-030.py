from flaskr import create_app
import tempfile, os, sqlite3
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# create a post
r = client.post('/add', data={'title': 'Test', 'body': 'Body', 'author': 'Author'})
assert r.status_code == 302
# get id from database
conn = sqlite3.connect(path)
cur = conn.cursor()
cur.execute('SELECT id FROM posts ORDER BY id DESC LIMIT 1')
row = cur.fetchone()
assert row is not None
post_id = row[0]
conn.close()
# delete via POST
r = client.post(f'/{post_id}/delete')
assert r.status_code == 302
assert r.headers['Location'] == '/'

from flaskr import create_app
import tempfile, os, sqlite3
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# create a post
r = client.post('/add', data={'title': 'Test', 'body': 'Body', 'author': 'Author'})
assert r.status_code == 302
# get id from database
conn = sqlite3.connect(path)
cur = conn.cursor()
cur.execute('SELECT id FROM posts ORDER BY id DESC LIMIT 1')
row = cur.fetchone()
assert row is not None
post_id = row[0]
conn.close()
# GET request
r = client.get(f'/{post_id}/delete')
assert r.status_code == 405

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
# GET on non-existent id
r = client.get('/9999/delete')
assert r.status_code == 405
