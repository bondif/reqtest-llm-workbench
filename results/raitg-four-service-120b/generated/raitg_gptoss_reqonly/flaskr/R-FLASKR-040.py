import os, tempfile
from flaskr import create_app
fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# create initial post (id will be 1 in a fresh DB)
res = client.post('/create', data={'title': 'Orig', 'body': 'Orig body'})
assert res.status_code == 302
# update with a valid non‑empty title
upd = client.post('/1/update', data={'title': 'New Title', 'body': 'Updated body'})
assert upd.status_code == 200
# verify the title was changed by fetching the post page
page = client.get('/')
assert b'New Title' in page.data


import os, tempfile
from flaskr import create_app
fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# create initial post (id will be 1)
res = client.post('/create', data={'title': 'Orig', 'body': 'Orig body'})
assert res.status_code == 302
# attempt update without title
upd = client.post('/1/update', data={'body': 'Updated body'})
assert upd.status_code == 400


import os, tempfile
from flaskr import create_app
fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
# create initial post (id will be 1)
res = client.post('/create', data={'title': 'Orig', 'body': 'Orig body'})
assert res.status_code == 302
# update with minimal non‑empty title (length 1)
upd = client.post('/1/update', data={'title': 'a', 'body': 'b'})
assert upd.status_code == 200
page = client.get('/')
assert b'>a<' in page.data
