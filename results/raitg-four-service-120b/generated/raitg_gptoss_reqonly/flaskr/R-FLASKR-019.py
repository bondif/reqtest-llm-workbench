from flaskr import create_app
import tempfile, os, sqlite3

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

# register and login author
client.post('/auth/register', data={'username': 'author', 'password': 'pw'})
client.post('/auth/login', data={'username': 'author', 'password': 'pw'})
# create a post
client.post('/create', data={'title': 'Original', 'body': 'Body'})
# fetch post id directly from DB
conn = sqlite3.connect(db_path)
post_id = conn.execute('SELECT id FROM post WHERE title=?', ('Original',)).fetchone()[0]
conn.close()
# update as author
resp = client.post(f'/{post_id}/update', data={'title': 'Edited', 'body': 'New'})
assert resp.status_code == 200
# verify DB update
conn = sqlite3.connect(db_path)
new_title = conn.execute('SELECT title FROM post WHERE id=?', (post_id,)).fetchone()[0]
conn.close()
assert new_title == 'Edited'

from flaskr import create_app
import tempfile, os, sqlite3

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# author registers, logs in, creates post
client.post('/auth/register', data={'username': 'author', 'password': 'pw'})
client.post('/auth/login', data={'username': 'author', 'password': 'pw'})
client.post('/create', data={'title': 'Secret', 'body': 'Top'} )
conn = sqlite3.connect(db_path)
post_id = conn.execute('SELECT id FROM post WHERE title=?', ('Secret',)).fetchone()[0]
conn.close()
# logout author
client.get('/auth/logout')
# intruder registers and logs in
client.post('/auth/register', data={'username': 'intruder', 'password': 'pw2'})
client.post('/auth/login', data={'username': 'intruder', 'password': 'pw2'})
# intruder attempts update
resp = client.post(f'/{post_id}/update', data={'title': 'Hacked', 'body': 'X'})
assert resp.status_code == 403
# ensure title unchanged
conn = sqlite3.connect(db_path)
orig_title = conn.execute('SELECT title FROM post WHERE id=?', (post_id,)).fetchone()[0]
conn.close()
assert orig_title == 'Secret'

from flaskr import create_app
import tempfile, os, sqlite3

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# setup author and post
client.post('/auth/register', data={'username': 'author', 'password': 'pw'})
client.post('/auth/login', data={'username': 'author', 'password': 'pw'})
client.post('/create', data={'title': 'LongTitle', 'body': 'Body'})
conn = sqlite3.connect(db_path)
post_id = conn.execute('SELECT id FROM post WHERE title=?', ('LongTitle',)).fetchone()[0]
conn.close()
# boundary update: title length 1
resp = client.post(f'/{post_id}/update', data={'title': 'A', 'body': 'B'})
assert resp.status_code == 200
conn = sqlite3.connect(db_path)
new_title = conn.execute('SELECT title FROM post WHERE id=?', (post_id,)).fetchone()[0]
conn.close()
assert new_title == 'A'
