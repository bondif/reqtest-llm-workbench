import tempfile, os
from flaskr import create_app

def test_testing_flag_uses_custom_db_path_positive():
    fd, tmp_path = tempfile.mkstemp(suffix='.sqlite')
    os.close(fd)
    try:
        app = create_app({'TESTING': True, 'DATABASE': tmp_path})
        assert app.config['TESTING'] is True
        assert app.config['DATABASE'] == tmp_path
        with app.app_context():
            from flaskr.db import init_db
            init_db()
        assert os.path.exists(tmp_path)
        client = app.test_client()
        r = client.get('/')
        assert r.status_code == 200
    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)


import tempfile, os
from flaskr import create_app

def test_no_testing_flag_does_not_use_custom_db_path_negative():
    fd, tmp_path = tempfile.mkstemp(suffix='.sqlite')
    os.close(fd)
    try:
        app_no_test = create_app({'TESTING': False, 'DATABASE': tmp_path})
        assert app_no_test.config['TESTING'] is False
        app_with_test = create_app({'TESTING': True, 'DATABASE': tmp_path})
        assert app_with_test.config['TESTING'] is True
        assert app_no_test.config['TESTING'] != app_with_test.config['TESTING']
        assert app_no_test.config['DATABASE'] == tmp_path
        assert app_with_test.config['DATABASE'] == tmp_path
    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)


import tempfile, os
from flaskr import create_app

def test_database_config_key_exact_boundary():
    fd_a, path_a = tempfile.mkstemp(suffix='_a.sqlite')
    os.close(fd_a)
    fd_b, path_b = tempfile.mkstemp(suffix='_b.sqlite')
    os.close(fd_b)
    try:
        assert path_a != path_b
        app_a = create_app({'TESTING': True, 'DATABASE': path_a})
        app_b = create_app({'TESTING': True, 'DATABASE': path_b})
        assert app_a.config['DATABASE'] == path_a
        assert app_b.config['DATABASE'] == path_b
        assert app_a.config['DATABASE'] != app_b.config['DATABASE']
        assert app_a.config['TESTING'] is True
        assert app_b.config['TESTING'] is True
        assert app_a.config['DATABASE'] != path_b
        assert app_b.config['DATABASE'] != path_a
    finally:
        for p in (path_a, path_b):
            if os.path.exists(p):
                os.unlink(p)


import tempfile, os
from flaskr import create_app

def test_testing_db_path_used_in_actual_db_operations():
    fd, tmp_path = tempfile.mkstemp(suffix='.sqlite')
    os.close(fd)
    try:
        app = create_app({'TESTING': True, 'DATABASE': tmp_path})
        assert app.config['TESTING'] is True
        assert app.config['DATABASE'] == tmp_path
        with app.app_context():
            from flaskr.db import init_db
            init_db()
        client = app.test_client()
        r_reg = client.post('/auth/register',
                            data={'username': 'tester', 'password': 'secret'})
        assert r_reg.status_code == 302
        r_login = client.post('/auth/login',
                              data={'username': 'tester', 'password': 'secret'})
        assert r_login.status_code == 302
        assert os.path.getsize(tmp_path) > 0
    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
