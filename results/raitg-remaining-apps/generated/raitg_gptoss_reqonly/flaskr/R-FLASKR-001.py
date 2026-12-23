from flaskr import create_app
from flaskr.db import get_db
import tempfile, os, datetime
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
with app.app_context():
    db = get_db()
    now = datetime.datetime.utcnow()
    db.execute('INSERT INTO posts (title, body, created) VALUES (?, ?, ?)', ('First', 'Body', now))
    db.execute('INSERT INTO posts (title, body, created) VALUES (?, ?, ?)', ('Second', 'Body', now + datetime.timedelta(seconds=1)))
    db.commit()
r = client.get('/')
assert r.status_code == 200
data = r.data.decode()
assert 'Second' in data
assert 'First' in data
assert data.index('Second') < data.index('First')

from flaskr import create_app
from flaskr.db import get_db
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
with app.app_context():
    db = get_db()
    db.execute('DROP TABLE posts')
    db.commit()
r = client.get('/')
assert r.status_code == 500

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
r = client.get('/')
assert r.status_code == 200
data = r.data.decode()
assert 'No posts yet.' in data
