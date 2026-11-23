import tempfile, os, sqlite3
from flaskr import create_app, db as flaskr_db

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
with app.app_context():
    flaskr_db.init_db()
client = app.test_client()
resp = client.get('/')
assert resp.status_code == 200
assert b'No entries here so far' in resp.data

import tempfile, os
from flaskr import create_app, db as flaskr_db

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
with app.app_context():
    flaskr_db.init_db()
client = app.test_client()
resp = client.post('/')
assert resp.status_code == 405

import tempfile, os, sqlite3
from flaskr import create_app, db as flaskr_db

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
with app.app_context():
    flaskr_db.init_db()
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("INSERT INTO user (username, password) VALUES ('tester', 'pwd')")
    cur.execute("INSERT INTO post (author_id, title, body) VALUES (1, 'One', 'Body')")
    conn.commit()
    conn.close()
client = app.test_client()
resp = client.get('/')
assert resp.status_code == 200
assert b'One' in resp.data
assert b'No entries here so far' not in resp.data
