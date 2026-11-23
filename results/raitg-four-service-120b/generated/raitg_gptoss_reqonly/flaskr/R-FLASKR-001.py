import os, tempfile, sqlite3
from flaskr import create_app, db as flaskr_db

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})

with app.app_context():
    flaskr_db.init_db()
    conn = flaskr_db.get_db()
    conn.execute("INSERT INTO user (username, password) VALUES (?, ?)", ('tester', 'test'))
    user_id = conn.execute('SELECT id FROM user WHERE username = ?', ('tester',)).fetchone()[0]
    conn.execute("INSERT INTO post (author_id, title, body, created) VALUES (?, ?, ?, ?)",
                 (user_id, 'Newer Post', 'body', '2023-01-02 12:00:00'))
    conn.execute("INSERT INTO post (author_id, title, body, created) VALUES (?, ?, ?, ?)",
                 (user_id, 'Older Post', 'body', '2023-01-01 12:00:00'))
    conn.commit()

client = app.test_client()
resp = client.get('/')
assert resp.status_code == 200
html = resp.data.decode()
assert 'Newer Post' in html
assert 'Older Post' in html
assert html.find('Newer Post') < html.find('Older Post')

import os, tempfile
from flaskr import create_app

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
resp = client.post('/')
assert resp.status_code == 405

import os, tempfile, sqlite3
from flaskr import create_app, db as flaskr_db

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})

with app.app_context():
    flaskr_db.init_db()
    conn = flaskr_db.get_db()
    conn.execute("INSERT INTO user (username, password) VALUES (?, ?)", ('solo', 'pwd'))
    user_id = conn.execute('SELECT id FROM user WHERE username = ?', ('solo',)).fetchone()[0]
    conn.execute("INSERT INTO post (author_id, title, body, created) VALUES (?, ?, ?, ?)",
                 (user_id, 'Only Post', 'body', '2023-01-01 00:00:00'))
    conn.commit()

client = app.test_client()
resp = client.get('/')
assert resp.status_code == 200
html = resp.data.decode()
assert 'Only Post' in html
assert html.count('Only Post') == 1
