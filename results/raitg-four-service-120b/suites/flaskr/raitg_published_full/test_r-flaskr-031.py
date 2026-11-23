import tempfile, os
from flaskr import create_app

def test_testing_flag_sets_custom_db_path():
    fd, tmp_path = tempfile.mkstemp(suffix='.sqlite')
    os.close(fd)
    try:
        app = create_app({'TESTING': True, 'DATABASE': tmp_path})
        assert app.config['DATABASE'] == tmp_path
        assert app.config['TESTING'] is True
    finally:
        os.unlink(tmp_path)
import tempfile, os
from flaskr import create_app

def test_no_test_config_uses_default_db_path():
    fd, tmp_path = tempfile.mkstemp(suffix='.sqlite')
    os.close(fd)
    try:
        app = create_app()
        db_path = app.config['DATABASE']
        assert db_path != tmp_path
        assert db_path.endswith('flaskr.sqlite')
        assert app.instance_path in db_path
    finally:
        os.unlink(tmp_path)
from flaskr import create_app

def test_empty_string_db_path_stored_verbatim():
    app = create_app({'TESTING': True, 'DATABASE': ''})
    assert app.config['DATABASE'] == ''
    assert app.config['TESTING'] is True
    default_suffix = 'flaskr.sqlite'
    assert not app.config['DATABASE'].endswith(default_suffix)
import tempfile, os
from flaskr import create_app

def test_custom_db_path_not_equal_to_default_instance_path():
    fd, tmp_path = tempfile.mkstemp(suffix='.sqlite')
    os.close(fd)
    try:
        test_app = create_app({'TESTING': True, 'DATABASE': tmp_path})
        default_app = create_app()
        test_db = test_app.config['DATABASE']
        default_db = default_app.config['DATABASE']
        assert test_db == tmp_path
        assert default_db != tmp_path
        assert test_db != default_db
        assert default_db.endswith('flaskr.sqlite')
    finally:
        os.unlink(tmp_path)
import tempfile, os
from flaskr import create_app

def test_hello_endpoint_reachable_with_testing_config():
    fd, tmp_path = tempfile.mkstemp(suffix='.sqlite')
    os.close(fd)
    try:
        app = create_app({'TESTING': True, 'DATABASE': tmp_path})
        assert app.config['DATABASE'] == tmp_path
        client = app.test_client()
        r = client.get('/hello')
        assert r.status_code == 200
        assert r.data == b'Hello, World!'
    finally:
        os.unlink(tmp_path)
