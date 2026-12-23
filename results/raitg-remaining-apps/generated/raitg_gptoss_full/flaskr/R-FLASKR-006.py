from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
with app.app_context():
    from flaskr.db import init_db
    init_db()
r = client.post('/auth/register', data={'username':'alice','password':'secret'})
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'
with app.app_context():
    from flaskr.db import get_db
    db = get_db()
    user = db.execute('SELECT * FROM user WHERE username = ?', ('alice',)).fetchone()
    assert user is not None
    assert user['username'] == 'alice'

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
with app.app_context():
    from flaskr.db import init_db
    init_db()
r = client.post('/auth/register', data={'username':'bob','password':'secret'})
assert r.status_code == 302
r = client.post('/auth/register', data={'username':'bob','password':'secret'})
assert r.status_code == 200
assert b'User bob is already registered.' in r.data
with app.app_context():
    from flaskr.db import get_db
    db = get_db()
    count = db.execute('SELECT COUNT(*) FROM user WHERE username = ?', ('bob',)).fetchone()[0]
    assert count == 1

from flaskr import create_app
import tempfile, os
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
with app.app_context():
    from flaskr.db import init_db
    init_db()
r = client.post('/auth/register', data={'username':'','password':'secret'})
assert r.status_code == 200
assert b'Username is required.' in r.data
with app.app_context():
    from flaskr.db import get_db
    db = get_db()
    count = db.execute('SELECT COUNT(*) FROM user').fetchone()[0]
    assert count == 0
