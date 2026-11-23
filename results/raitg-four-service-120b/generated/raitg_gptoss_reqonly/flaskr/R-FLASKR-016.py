import tempfile, os
from app import create_app

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

resp = client.post('/create', data={'title': 'My Title', 'content': 'Body'})
assert resp.status_code == 200
assert b'Title is required.' not in resp.data

os.unlink(db_path)

import tempfile, os
from app import create_app

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

resp = client.post('/create', data={'content': 'Body'})
assert resp.status_code == 200
assert b'Title is required.' in resp.data

os.unlink(db_path)

import tempfile, os
from app import create_app

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

resp = client.post('/create', data={'title': '', 'content': 'Body'})
assert resp.status_code == 200
assert b'Title is required.' in resp.data

os.unlink(db_path)
