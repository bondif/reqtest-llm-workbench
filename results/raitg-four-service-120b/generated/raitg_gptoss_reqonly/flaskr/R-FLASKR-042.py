import os, tempfile, sqlite3
from app import create_app

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
runner = app.test_cli_runner()
result = runner.invoke(['init-db'])
assert result.exit_code == 0
conn = sqlite3.connect(db_path)
cur = conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='user'")
rows = cur.fetchall()
conn.close()
os.unlink(db_path)
assert rows == [('user',)]

import os, tempfile, sqlite3
from app import create_app, get_db

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
runner = app.test_cli_runner()
with app.app_context():
    old_conn = get_db()
    old_conn.execute('SELECT 1')
    result = runner.invoke(['init-db'])
    assert result.exit_code == 0
    try:
        old_conn.execute('SELECT 1')
        assert False, 'old connection should be closed'
    except sqlite3.ProgrammingError as e:
        assert 'closed' in str(e)
os.unlink(db_path)

import os, tempfile
from app import create_app

dir_path = tempfile.mkdtemp()
app = create_app({'TESTING': True, 'DATABASE': dir_path})
runner = app.test_cli_runner()
result = runner.invoke(['init-db'])
assert result.exit_code != 0
output = result.output.lower()
assert 'unable' in output or 'error' in output
os.rmdir(dir_path)
