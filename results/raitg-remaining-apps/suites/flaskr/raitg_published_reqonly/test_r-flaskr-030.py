import tempfile, os
from flaskr import create_app

fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})

with app.app_context():
    from flaskr.db import get_db, init_db
    init_db()

client = app.test_client()

r = client.post('/auth/register', data={'username': 'tester', 'password': 'secret'})
assert r.status_code == 302

r = client.post('/auth/login', data={'username': 'tester', 'password': 'secret'})
assert r.status_code == 302

r = client.post('/create', data={'title': 'Hello', 'body': 'World'})
assert r.status_code == 302

r = client.get('/1/delete')
assert r.status_code == 405

os.unlink(path)

def test_delete_get_returns_405():
    fd2, path2 = tempfile.mkstemp()
    os.close(fd2)
    app2 = create_app({'TESTING': True, 'DATABASE': path2})
    with app2.app_context():
        from flaskr.db import init_db
        init_db()
    c = app2.test_client()
    c.post('/auth/register', data={'username': 'u1', 'password': 'p1'})
    c.post('/auth/login', data={'username': 'u1', 'password': 'p1'})
    c.post('/create', data={'title': 'T', 'body': 'B'})
    resp = c.get('/1/delete')
    assert resp.status_code == 405
    os.unlink(path2)

import tempfile, os
from flaskr import create_app

def test_delete_post_succeeds_not_405():
    fd, path = tempfile.mkstemp()
    os.close(fd)
    app = create_app({'TESTING': True, 'DATABASE': path})
    with app.app_context():
        from flaskr.db import init_db
        init_db()
    c = app.test_client()
    c.post('/auth/register', data={'username': 'poster', 'password': 'pass'})
    c.post('/auth/login', data={'username': 'poster', 'password': 'pass'})
    r = c.post('/create', data={'title': 'My Post', 'body': 'Content'})
    assert r.status_code == 302
    r2 = c.post('/1/delete')
    assert r2.status_code == 302
    assert r2.status_code != 405
    os.unlink(path)

import tempfile, os
from flaskr import create_app

def test_delete_get_boundary_id_zero_and_one():
    fd, path = tempfile.mkstemp()
    os.close(fd)
    app = create_app({'TESTING': True, 'DATABASE': path})
    with app.app_context():
        from flaskr.db import init_db
        init_db()
    c = app.test_client()
    c.post('/auth/register', data={'username': 'bvuser', 'password': 'bvpass'})
    c.post('/auth/login', data={'username': 'bvuser', 'password': 'bvpass'})
    c.post('/create', data={'title': 'BV Post', 'body': 'BV Body'})
    r0 = c.get('/0/delete')
    assert r0.status_code == 405
    r1 = c.get('/1/delete')
    assert r1.status_code == 405
    r2 = c.get('/2/delete')
    assert r2.status_code == 405
    assert r0.status_code != 200
    assert r1.status_code != 200
    assert r2.status_code != 200
    os.unlink(path)

import tempfile, os
from flaskr import create_app

def test_delete_head_also_rejected():
    fd, path = tempfile.mkstemp()
    os.close(fd)
    app = create_app({'TESTING': True, 'DATABASE': path})
    with app.app_context():
        from flaskr.db import init_db
        init_db()
    c = app.test_client()
    c.post('/auth/register', data={'username': 'headuser', 'password': 'hp'})
    c.post('/auth/login', data={'username': 'headuser', 'password': 'hp'})
    c.post('/create', data={'title': 'H Post', 'body': 'H Body'})
    r_head = c.open('/1/delete', method='HEAD')
    assert r_head.status_code == 405
    r_put = c.open('/1/delete', method='PUT')
    assert r_put.status_code == 405
    assert r_head.status_code != 200
    assert r_put.status_code != 302
    os.unlink(path)