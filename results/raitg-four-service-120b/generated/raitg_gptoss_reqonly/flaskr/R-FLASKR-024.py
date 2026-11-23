import os, tempfile, sqlite3
from flaskr import create_app

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

# create schema and insert a user and a post
conn = sqlite3.connect(db_path)
cur = conn.cursor()
cur.execute('''CREATE TABLE user (id INTEGER PRIMARY KEY, username TEXT NOT NULL UNIQUE, password TEXT NOT NULL);''')
cur.execute('''CREATE TABLE post (id INTEGER PRIMARY KEY, author_id INTEGER NOT NULL, title TEXT NOT NULL, body TEXT NOT NULL, created TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY (author_id) REFERENCES user (id));''')
cur.execute("INSERT INTO user (id, username, password) VALUES (1, 'alice', 'hash');")
cur.execute("INSERT INTO post (id, author_id, title, body) VALUES (1, 1, 'Hello', 'World');")
conn.commit()
conn.close()

resp = client.get('/')
assert resp.status_code == 200
data = resp.get_json()
assert isinstance(data, list)
assert len(data) == 1
post = data[0]
assert post.get('author') == 'alice'
assert post.get('title') == 'Hello'
assert post.get('body') == 'World'

import os, tempfile, sqlite3
from flaskr import create_app

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

# create schema and insert a post with missing author
conn = sqlite3.connect(db_path)
cur = conn.cursor()
cur.execute('''CREATE TABLE user (id INTEGER PRIMARY KEY, username TEXT NOT NULL UNIQUE, password TEXT NOT NULL);''')
cur.execute('''CREATE TABLE post (id INTEGER PRIMARY KEY, author_id INTEGER NOT NULL, title TEXT NOT NULL, body TEXT NOT NULL, created TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY (author_id) REFERENCES user (id));''')
cur.execute("INSERT INTO post (id, author_id, title, body) VALUES (1, 999, 'Orphan', 'No author');")
conn.commit()
conn.close()

resp = client.get('/')
assert resp.status_code == 500

import os, tempfile, sqlite3
from flaskr import create_app

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()

# create schema only, no data
conn = sqlite3.connect(db_path)
cur = conn.cursor()
cur.execute('''CREATE TABLE user (id INTEGER PRIMARY KEY, username TEXT NOT NULL UNIQUE, password TEXT NOT NULL);''')
cur.execute('''CREATE TABLE post (id INTEGER PRIMARY KEY, author_id INTEGER NOT NULL, title TEXT NOT NULL, body TEXT NOT NULL, created TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY (author_id) REFERENCES user (id));''')
conn.commit()
conn.close()

resp = client.get('/')
assert resp.status_code == 200
data = resp.get_json()
assert isinstance(data, list)
assert len(data) == 0
