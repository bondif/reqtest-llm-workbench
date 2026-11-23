import os, tempfile
from flaskr import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
runner = app.test_cli_runner()
result = runner.invoke(args=['init-db'])
assert result.exit_code == 0
assert result.output.strip().endswith('Initialized the database.')
assert os.path.isfile(db_path)
client = app.test_client()
resp = client.get('/hello')
assert resp.status_code == 200
assert b'Hello, World!' in resp.data

import os, tempfile, shutil
from flaskr import create_app
tmp_dir = tempfile.mkdtemp()
app = create_app({'TESTING': True, 'DATABASE': tmp_dir})
runner = app.test_cli_runner()
result = runner.invoke(args=['init-db'])
assert result.exit_code != 0
assert not os.path.isfile(tmp_dir)
shutil.rmtree(tmp_dir)

import os, tempfile
from flaskr import create_app
app = create_app({'TESTING': True, 'DATABASE': ''})
runner = app.test_cli_runner()
result = runner.invoke(args=['init-db'])
assert result.exit_code != 0
assert app.config['DATABASE'] == ''
