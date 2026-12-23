from flaskr import create_app
import tempfile, os, uuid
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
user = f'user_{uuid.uuid4().hex[:8]}'
client.post('/auth/register', data={'username': user, 'password': 'pass'})
client.post('/auth/login', data={'username': user, 'password': 'pass'})
client.post('/create', data={'title': 'Test', 'body': 'Body', 'tags': ''})
with app.app_context():
    from flaskr import models
    post = models.Post.query.filter_by(title='Test').first()
    post_id = post.id
r = client.get(f'/{post_id}/update')
assert r.status_code == 200
assert b'Update Post' in r.data

from flaskr import create_app
import tempfile, os, uuid
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
user = f'user_{uuid.uuid4().hex[:8]}'
client.post('/auth/register', data={'username': user, 'password': 'pass'})
client.post('/auth/login', data={'username': user, 'password': 'pass'})
client.post('/create', data={'title': 'Test', 'body': 'Body', 'tags': ''})
with app.app_context():
    from flaskr import models
    post = models.Post.query.filter_by(title='Test').first()
    post_id = post.id
anon_client = app.test_client()
r = anon_client.get(f'/{post_id}/update')
assert r.status_code == 302
assert r.headers['Location'] == '/auth/login'

from flaskr import create_app
import tempfile, os, uuid
fd, path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})
client = app.test_client()
user = f'user_{uuid.uuid4().hex[:8]}'
client.post('/auth/register', data={'username': user, 'password': 'pass'})
client.post('/auth/login', data={'username': user, 'password': 'pass'})
client.post('/create', data={'title': 'Test', 'body': 'Body', 'tags': ''})
with app.app_context():
    from flaskr import models
    post = models.Post.query.filter_by(title='Test').first()
    post_id = post.id
r = client.get('/0/update')
assert r.status_code == 404
