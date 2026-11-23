import os, tempfile
from flaskr import create_app, db as flaskr_db
fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    flaskr_db.init_db()
    conn = flaskr_db.get_db()
    conn.execute("INSERT INTO user (username, password) VALUES (?, ?)", ('alice', 'pw'))
    conn.commit()
    user_id = conn.execute("SELECT id FROM user WHERE username = 'alice'").fetchone()['id']
    conn.execute(
        "INSERT INTO post (title, body, author_id, created) VALUES (?, ?, ?, ?)",
        ('Old Post', 'body', user_id, '2023-01-01 00:00:00')
    )
    conn.execute(
        "INSERT INTO post (title, body, author_id, created) VALUES (?, ?, ?, ?)",
        ('New Post', 'body', user_id, '2023-01-02 00:00:00')
    )
    conn.commit()
client = app.test_client()
resp = client.get('/')
assert resp.status_code == 200
html = resp.data.decode()
assert html.find('New Post') < html.find('Old Post')
assert html.count('New Post') == 1
assert html.count('Old Post') == 1

import os, tempfile
from flaskr import create_app, db as flaskr_db
fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    flaskr_db.init_db()
client = app.test_client()
resp = client.get('/')
assert resp.status_code == 200
html = resp.data.decode()
assert '<h2>' not in html

import os, tempfile
from flaskr import create_app, db as flaskr_db
fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
with app.app_context():
    flaskr_db.init_db()
    conn = flaskr_db.get_db()
    conn.execute("INSERT INTO user (username, password) VALUES (?, ?)", ('bob', 'pw'))
    conn.commit()
    uid = conn.execute("SELECT id FROM user WHERE username = 'bob'").fetchone()['id']
    conn.execute(
        "INSERT INTO post (title, body, author_id, created) VALUES (?, ?, ?, ?)",
        ('Solo', 'body', uid, '2023-01-01 00:00:00')
    )
    conn.commit()
client = app.test_client()
resp = client.get('/')
assert resp.status_code == 200
html = resp.data.decode()
assert html.count('Solo') == 1
assert html.find('Solo') != -1
