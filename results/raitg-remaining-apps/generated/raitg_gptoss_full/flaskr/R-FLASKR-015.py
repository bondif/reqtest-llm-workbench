from flaskr import create_app
from flaskr.db import init_db, get_db
import tempfile, os

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
init_db()
client = app.test_client()

# register
r = client.post('/auth/register', data={'username':'u1','password':'p1'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'

# login
r = client.post('/auth/login', data={'username':'u1','password':'p1'})
assert r.status_code == 302
assert r.headers['Location'] == '/'

# count before
with app.app_context():
    cur = get_db().execute('SELECT COUNT(*) FROM post')
    before = cur.fetchone()[0]

# create post
r = client.post('/create', data={'title':'Hello','body':'World'})
assert r.status_code == 302
assert r.headers['Location'] == '/'

# count after
with app.app_context():
    cur = get_db().execute('SELECT COUNT(*) FROM post')
    after = cur.fetchone()[0]
assert after == before + 1

# verify title
with app.app_context():
    cur = get_db().execute('SELECT title FROM post')
    title = cur.fetchone()[0]
assert title == 'Hello'

from flaskr import create_app
from flaskr.db import init_db, get_db
import tempfile, os

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
init_db()
client = app.test_client()

# register
client.post('/auth/register', data={'username':'u2','password':'p2'})
client.post('/auth/login', data={'username':'u2','password':'p2'})

# count before
with app.app_context():
    before = get_db().execute('SELECT COUNT(*) FROM post').fetchone()[0]

# attempt create without title
r = client.post('/create', data={'title':'','body':'No title'})
assert r.status_code == 200
assert b'Title is required.' in r.data

# count after
with app.app_context():
    after = get_db().execute('SELECT COUNT(*) FROM post').fetchone()[0]
assert after == before

from flaskr import create_app
from flaskr.db import init_db, get_db
import tempfile, os

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
init_db()
client = app.test_client()

# register
client.post('/auth/register', data={'username':'u3','password':'p3'})
client.post('/auth/login', data={'username':'u3','password':'p3'})

# create post
client.post('/create', data={'title':'Boundary','body':'Test'})

# verify count is 1
with app.app_context():
    count = get_db().execute('SELECT COUNT(*) FROM post').fetchone()[0]
assert count == 1

# verify author_id
with app.app_context():
    row = get_db().execute('SELECT author_id FROM post').fetchone()
    author_id = row['author_id']
    user_id = get_db().execute('SELECT id FROM user WHERE username=?', ('u3',)).fetchone()['id']
assert author_id == user_id
