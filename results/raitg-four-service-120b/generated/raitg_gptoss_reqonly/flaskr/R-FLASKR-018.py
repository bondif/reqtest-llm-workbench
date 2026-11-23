import tempfile, os, re
from flaskr import create_app
fd, db = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db})
client = app.test_client()
# create a baseline post
client.post('/create', data={'title':'orig','text':'body'})
# extract the generated post id from the index page
index_html = client.get('/').data.decode()
match = re.search(r'href="/(\d+)/update"', index_html)
assert match
post_id = match.group(1)
# perform a valid update with a new title
resp = client.post(f'/{post_id}/update', data={'title':'new','text':'newbody'}, follow_redirects=True)
assert resp.status_code == 200
assert b'new' in resp.data

import tempfile, os, re
from flaskr import create_app
fd, db = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db})
client = app.test_client()
client.post('/create', data={'title':'orig','text':'body'})
index_html = client.get('/').data.decode()
post_id = re.search(r'href="/(\d+)/update"', index_html).group(1)
resp = client.post(f'/{post_id}/update', data={'text':'newbody'}, follow_redirects=True)
assert resp.status_code == 200
assert b'Title is required.' in resp.data

import tempfile, os, re
from flaskr import create_app
fd, db = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db})
client = app.test_client()
client.post('/create', data={'title':'orig','text':'body'})
post_id = re.search(r'href="/(\d+)/update"', client.get('/').data.decode()).group(1)
resp = client.post(f'/{post_id}/update', data={'title':'','text':'newbody'}, follow_redirects=True)
assert resp.status_code == 200
assert b'Title is required.' in resp.data
