import tempfile, os
from flaskr import create_app

def test_register_get_returns_200_with_username_and_password_fields():
    fd, path = tempfile.mkstemp()
    os.close(fd)
    app = create_app({'TESTING': True, 'DATABASE': path})
    with app.app_context():
        from flaskr.db import init_db
        init_db()
    client = app.test_client()
    r = client.get('/auth/register')
    assert r.status_code == 200
    assert b'name="username"' in r.data
    assert b'name="password"' in r.data
    os.unlink(path)
import tempfile, os
from flaskr import create_app

def test_nonexistent_auth_endpoint_returns_404():
    fd, path = tempfile.mkstemp()
    os.close(fd)
    app = create_app({'TESTING': True, 'DATABASE': path})
    with app.app_context():
        from flaskr.db import init_db
        init_db()
    client = app.test_client()
    r = client.get('/auth/nonexistent')
    assert r.status_code == 404
    assert b'name="username"' not in r.data
    assert b'name="password"' not in r.data
    os.unlink(path)
import tempfile, os
from flaskr import create_app

def test_register_form_field_names_are_exact_not_partial():
    fd, path = tempfile.mkstemp()
    os.close(fd)
    app = create_app({'TESTING': True, 'DATABASE': path})
    with app.app_context():
        from flaskr.db import init_db
        init_db()
    client = app.test_client()
    r = client.get('/auth/register')
    assert r.status_code == 200
    assert b'name="username"' in r.data
    assert b'name="password"' in r.data
    assert b'name="user"' not in r.data
    assert b'name="pass"' not in r.data
    assert b'name="uname"' not in r.data
    assert b'name="passwd"' not in r.data
    content_type = r.content_type
    assert 'text/html' in content_type
    os.unlink(path)
import tempfile, os
from flaskr import create_app

def test_register_get_response_contains_form_tag():
    fd, path = tempfile.mkstemp()
    os.close(fd)
    app = create_app({'TESTING': True, 'DATABASE': path})
    with app.app_context():
        from flaskr.db import init_db
        init_db()
    client = app.test_client()
    r = client.get('/auth/register')
    assert r.status_code == 200
    data_lower = r.data.lower()
    assert b'<form' in data_lower
    assert b'name="username"' in r.data
    assert b'name="password"' in r.data
    assert b'method' in data_lower
    os.unlink(path)
import tempfile, os
from flaskr import create_app

def test_register_get_not_405_method_not_allowed():
    fd, path = tempfile.mkstemp()
    os.close(fd)
    app = create_app({'TESTING': True, 'DATABASE': path})
    with app.app_context():
        from flaskr.db import init_db
        init_db()
    client = app.test_client()
    r_get = client.get('/auth/register')
    assert r_get.status_code == 200
    assert b'name="username"' in r_get.data
    assert b'name="password"' in r_get.data
    r_delete = client.delete('/auth/register')
    assert r_delete.status_code == 405
    os.unlink(path)
