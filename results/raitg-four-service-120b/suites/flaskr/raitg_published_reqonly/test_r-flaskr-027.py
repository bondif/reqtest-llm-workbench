import tempfile, os
from flaskr import create_app

def test_register_page_returns_200_with_username_and_password_fields():
    fd, path = tempfile.mkstemp()
    os.close(fd)
    app = create_app({'TESTING': True, 'DATABASE': path})
    client = app.test_client()
    r = client.get('/auth/register')
    assert r.status_code == 200
    assert b'name="username"' in r.data
    assert b'name="password"' in r.data


import tempfile, os
from flaskr import create_app

def test_nonexistent_auth_subpath_returns_404():
    fd, path = tempfile.mkstemp()
    os.close(fd)
    app = create_app({'TESTING': True, 'DATABASE': path})
    client = app.test_client()
    r = client.get('/auth/nonexistent')
    assert r.status_code == 404
    assert b'name="username"' not in r.data
    assert b'name="password"' not in r.data


import tempfile, os
from flaskr import create_app

def test_register_page_field_names_are_exact_strings():
    fd, path = tempfile.mkstemp()
    os.close(fd)
    app = create_app({'TESTING': True, 'DATABASE': path})
    client = app.test_client()
    r = client.get('/auth/register')
    assert r.status_code == 200
    assert b'name="username"' in r.data
    assert b'name="password"' in r.data
    assert b'name="user_name"' not in r.data
    assert b'name="passwd"' not in r.data
    assert b'name="user"' not in r.data
    assert b'name="pass"' not in r.data


import tempfile, os
from flaskr import create_app

def test_register_page_content_type_is_html():
    fd, path = tempfile.mkstemp()
    os.close(fd)
    app = create_app({'TESTING': True, 'DATABASE': path})
    client = app.test_client()
    r = client.get('/auth/register')
    assert r.status_code == 200
    content_type = r.headers.get('Content-Type', '')
    assert 'text/html' in content_type
    assert b'<form' in r.data
    assert b'name="username"' in r.data
    assert b'name="password"' in r.data
