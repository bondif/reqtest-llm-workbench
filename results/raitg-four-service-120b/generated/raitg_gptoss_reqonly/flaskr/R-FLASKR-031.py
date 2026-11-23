from flaskr import create_app
import tempfile, os
fd, db_path = tempfile.mkstemp()
os.close(fd)
try:
    app = create_app({'TESTING': True, 'DATABASE': db_path})
    assert app.config.get('TESTING') is True
    assert app.config.get('DATABASE') == db_path
    client = app.test_client()
    resp = client.get('/')
    assert resp.status_code == 200
finally:
    os.unlink(db_path)

from flaskr import create_app
import tempfile, os
fd, db_path = tempfile.mkstemp()
os.close(fd)
try:
    app = create_app({'TESTING': False, 'DATABASE': db_path})
    # TESTING flag should be falsy or missing
    assert not app.config.get('TESTING')
    # The DATABASE config must not be the injected temporary path
    assert app.config.get('DATABASE') != db_path
    client = app.test_client()
    resp = client.get('/')
    assert resp.status_code == 200
finally:
    os.unlink(db_path)

from flaskr import create_app
import tempfile, shutil, os
dir_path = tempfile.mkdtemp()
try:
    app = create_app({'TESTING': True, 'DATABASE': dir_path})
    assert app.config.get('DATABASE') == dir_path
    client = app.test_client()
    resp = client.get('/')
    assert resp.status_code == 500
finally:
    shutil.rmtree(dir_path)
