import tempfile, os, sqlite3
from flaskr import create_app

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

r = client.post('/post', data={'title': 'Hello', 'body': 'World'}, follow_redirects=True)
assert r.status_code == 200

conn = sqlite3.connect(path)
cur = conn.cursor()
cur.execute('SELECT id FROM posts ORDER BY id DESC LIMIT 1')
post_id = cur.fetchone()[0]
conn.close()

r = client.get(f'/{post_id}/update')
assert r.status_code == 200
assert b'value="Hello"' in r.data
assert b'World' in r.data

import tempfile, os
from flaskr import create_app

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

r = client.get('/9999/update')
assert r.status_code == 404

import tempfile, os, sqlite3
from flaskr import create_app

fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()

r = client.post('/post', data={'title': '', 'body': ''}, follow_redirects=True)
assert r.status_code == 200

conn = sqlite3.connect(path)
cur = conn.cursor()
cur.execute('SELECT id FROM posts ORDER BY id DESC LIMIT 1')
post_id = cur.fetchone()[0]
conn.close()

r = client.get(f'/{post_id}/update')
assert r.status_code == 200
assert b'value=""' in r.data
start = r.data.find(b'<textarea')
end = r.data.find(b'</textarea>', start)
assert start != -1 and end != -1
open_tag_end = r.data.find(b'>', start)
content = r.data[open_tag_end+1:end]
assert content.strip() == b''
