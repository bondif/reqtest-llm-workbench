from flaskr import create_app, get_db
import tempfile, os
fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# register and login
client.post('/auth/register', data={'username': 'u', 'password': 'p'})
client.post('/auth/login', data={'username': 'u', 'password': 'p'})
# create post
resp = client.post('/create', data={'title': 'T', 'body': 'B'})
assert resp.status_code == 302
assert resp.headers['Location'] == '/'
# verify DB row
with app.app_context():
    db = get_db()
    row = db.execute('SELECT title, body, author_id FROM post WHERE title = ?', ('T',)).fetchone()
    assert row is not None
    assert row['title'] == 'T'
    assert row['body'] == 'B'
    # author_id should match logged‑in user id (1)
    assert row['author_id'] == 1

from flaskr import create_app, get_db
import tempfile, os
fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
client.post('/auth/register', data={'username': 'u', 'password': 'p'})
client.post('/auth/login', data={'username': 'u', 'password': 'p'})
resp = client.post('/create', data={'title': '', 'body': 'B'})
assert resp.status_code == 200
assert b'Title is required.' in resp.data
with app.app_context():
    db = get_db()
    cnt = db.execute('SELECT COUNT(*) FROM post').fetchone()[0]
    assert cnt == 0

from flaskr import create_app, get_db
import tempfile, os
fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
client.post('/auth/register', data={'username': 'u', 'password': 'p'})
client.post('/auth/login', data={'username': 'u', 'password': 'p'})
resp = client.post('/create', data={'title': 'a', 'body': 'b'})
assert resp.status_code == 302
assert resp.headers['Location'] == '/'
with app.app_context():
    db = get_db()
    row = db.execute('SELECT title FROM post WHERE title = ?', ('a',)).fetchone()
    assert row is not None
    assert row['title'] == 'a'
# verify index page shows the title
idx = client.get('/')
assert idx.status_code == 200
assert b'a' in idx.data
