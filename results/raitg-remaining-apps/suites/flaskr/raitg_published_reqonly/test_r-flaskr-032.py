import tempfile, os
from flaskr import create_app

fd, path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': path})

with app.app_context():
    from flaskr.db import init_db
    init_db()

client = app.test_client()

r = client.post('/auth/register', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302

r = client.post('/auth/login', data={'username': 'alice', 'password': 'secret'})
assert r.status_code == 302

r = client.post('/create', data={'title': 'Hello World', 'body': 'First post body'})
assert r.status_code == 302

r = client.get('/')
assert r.status_code == 200
assert b'alice' in r.data
assert b'Hello World' in r.data

os.unlink(path)

def test_index_shows_single_post_author_name():
    fd2, path2 = tempfile.mkstemp()
    os.close(fd2)
    app2 = create_app({'TESTING': True, 'DATABASE': path2})
    with app2.app_context():
        from flaskr.db import init_db
        init_db()
    c2 = app2.test_client()
    c2.post('/auth/register', data={'username': 'alice', 'password': 'secret'})
    c2.post('/auth/login', data={'username': 'alice', 'password': 'secret'})
    c2.post('/create', data={'title': 'Hello World', 'body': 'First post body'})
    resp = c2.get('/')
    assert resp.status_code == 200
    assert b'alice' in resp.data
    assert b'Hello World' in resp.data
    os.unlink(path2)


import tempfile, os
from flaskr import create_app

def test_index_no_posts_no_author_shown():
    fd, path = tempfile.mkstemp()
    os.close(fd)
    app = create_app({'TESTING': True, 'DATABASE': path})
    with app.app_context():
        from flaskr.db import init_db
        init_db()
    client = app.test_client()
    resp = client.get('/')
    assert resp.status_code == 200
    assert b'ghost_user' not in resp.data
    assert b'<article' not in resp.data or b'ghost_user' not in resp.data
    os.unlink(path)


import tempfile, os
from flaskr import create_app

def test_index_shows_both_authors_for_two_posts():
    fd, path = tempfile.mkstemp()
    os.close(fd)
    app = create_app({'TESTING': True, 'DATABASE': path})
    with app.app_context():
        from flaskr.db import init_db
        init_db()
    client = app.test_client()

    client.post('/auth/register', data={'username': 'bob', 'password': 'pw1'})
    client.post('/auth/login', data={'username': 'bob', 'password': 'pw1'})
    r = client.post('/create', data={'title': 'Bob Post', 'body': 'body by bob'})
    assert r.status_code == 302
    client.get('/auth/logout')

    client.post('/auth/register', data={'username': 'carol', 'password': 'pw2'})
    client.post('/auth/login', data={'username': 'carol', 'password': 'pw2'})
    r = client.post('/create', data={'title': 'Carol Post', 'body': 'body by carol'})
    assert r.status_code == 302
    client.get('/auth/logout')

    resp = client.get('/')
    assert resp.status_code == 200
    assert b'bob' in resp.data
    assert b'carol' in resp.data
    assert b'Bob Post' in resp.data
    assert b'Carol Post' in resp.data
    os.unlink(path)


import tempfile, os
from flaskr import create_app

def test_index_author_name_exact_match_not_partial():
    fd, path = tempfile.mkstemp()
    os.close(fd)
    app = create_app({'TESTING': True, 'DATABASE': path})
    with app.app_context():
        from flaskr.db import init_db
        init_db()
    client = app.test_client()

    client.post('/auth/register', data={'username': 'dave', 'password': 'pw'})
    client.post('/auth/login', data={'username': 'dave', 'password': 'pw'})
    r = client.post('/create', data={'title': 'Dave Title', 'body': 'dave body'})
    assert r.status_code == 302

    resp = client.get('/')
    assert resp.status_code == 200
    data = resp.data
    assert b'dave' in data
    assert b'Dave Title' in data
    assert b'dav\x00' not in data
    assert data.count(b'dave') >= 1
    os.unlink(path)


import tempfile, os
from flaskr import create_app

def test_index_author_absent_when_different_user_registered_but_no_post():
    fd, path = tempfile.mkstemp()
    os.close(fd)
    app = create_app({'TESTING': True, 'DATABASE': path})
    with app.app_context():
        from flaskr.db import init_db
        init_db()
    client = app.test_client()

    client.post('/auth/register', data={'username': 'eve', 'password': 'pw'})

    client.post('/auth/register', data={'username': 'frank', 'password': 'pw2'})
    client.post('/auth/login', data={'username': 'frank', 'password': 'pw2'})
    r = client.post('/create', data={'title': 'Frank Post', 'body': 'frank body'})
    assert r.status_code == 302
    client.get('/auth/logout')

    resp = client.get('/')
    assert resp.status_code == 200
    assert b'frank' in resp.data
    assert b'Frank Post' in resp.data
    assert b'eve' not in resp.data
    os.unlink(path)
