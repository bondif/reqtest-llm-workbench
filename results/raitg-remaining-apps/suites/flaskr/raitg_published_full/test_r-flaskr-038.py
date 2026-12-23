import tempfile, os
from flaskr import create_app

def test_create_get_authenticated_returns_200():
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
    r = client.get('/create')
    assert r.status_code == 200
    assert b'<form' in r.data
import tempfile, os
from flaskr import create_app

def test_create_get_unauthenticated_returns_302_not_200():
    fd, path = tempfile.mkstemp()
    os.close(fd)
    app = create_app({'TESTING': True, 'DATABASE': path})
    with app.app_context():
        from flaskr.db import init_db
        init_db()
    client = app.test_client()
    r = client.get('/create')
    assert r.status_code == 302
    assert r.status_code != 200
    assert '/auth/login' in r.headers['Location']
import tempfile, os
from flaskr import create_app

def test_create_get_after_login_logout_login_returns_200():
    fd, path = tempfile.mkstemp()
    os.close(fd)
    app = create_app({'TESTING': True, 'DATABASE': path})
    with app.app_context():
        from flaskr.db import init_db
        init_db()
    client = app.test_client()
    client.post('/auth/register', data={'username': 'bob', 'password': 'pass'})
    client.post('/auth/login', data={'username': 'bob', 'password': 'pass'})
    client.get('/auth/logout')
    r_unauth = client.get('/create')
    assert r_unauth.status_code == 302
    assert r_unauth.status_code != 200
    client.post('/auth/login', data={'username': 'bob', 'password': 'pass'})
    r_auth = client.get('/create')
    assert r_auth.status_code == 200
    assert b'<form' in r_auth.data
import tempfile, os
from flaskr import create_app

def test_create_get_response_body_contains_form_fields():
    fd, path = tempfile.mkstemp()
    os.close(fd)
    app = create_app({'TESTING': True, 'DATABASE': path})
    with app.app_context():
        from flaskr.db import init_db
        init_db()
    client = app.test_client()
    client.post('/auth/register', data={'username': 'carol', 'password': 'pw'})
    client.post('/auth/login', data={'username': 'carol', 'password': 'pw'})
    r = client.get('/create')
    assert r.status_code == 200
    assert b'title' in r.data
    assert b'body' in r.data
    assert b'<form' in r.data
import tempfile, os
from flaskr import create_app

def test_create_get_wrong_method_post_unauthenticated_returns_302():
    fd, path = tempfile.mkstemp()
    os.close(fd)
    app = create_app({'TESTING': True, 'DATABASE': path})
    with app.app_context():
        from flaskr.db import init_db
        init_db()
    client = app.test_client()
    r = client.post('/create', data={'title': 'x', 'body': 'y'})
    assert r.status_code == 302
    assert r.status_code != 200
    assert '/auth/login' in r.headers['Location']
