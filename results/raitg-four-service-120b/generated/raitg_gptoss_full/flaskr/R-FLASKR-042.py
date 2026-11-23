import os, tempfile, sqlite3
from flaskr import create_app
from flaskr.db import get_db

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
runner = app.test_cli_runner()

with app.app_context():
    # open an initial connection before init-db
    old_conn = get_db()
    # run init-db which should close old_conn and recreate schema
    result = runner.invoke(['init-db'])
    assert result.exit_code == 0
    # old connection must be closed; using it raises ProgrammingError
    try:
        old_conn.execute('SELECT 1')
        raise AssertionError('Old connection was not closed')
    except sqlite3.ProgrammingError:
        pass
    # a fresh connection should see the schema
    new_conn = get_db()
    row = new_conn.execute('SELECT name FROM sqlite_master WHERE type="table" AND name="user"').fetchone()
    assert row is not None

import os, tempfile
from flaskr import create_app

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
runner = app.test_cli_runner()
result = runner.invoke(['init-db'])
assert result.exit_code == 0
assert b'Initialized the database.' in result.output.encode()
with app.app_context():
    from flaskr.db import get_db
    conn = get_db()
    row = conn.execute('SELECT name FROM sqlite_master WHERE type="table" AND name="user"').fetchone()
    assert row is not None

import os, tempfile
from flaskr import create_app

fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
runner = app.test_cli_runner()
# first initialization
res1 = runner.invoke(['init-db'])
assert res1.exit_code == 0
# second initialization (boundary of repeated calls)
res2 = runner.invoke(['init-db'])
assert res2.exit_code == 0
with app.app_context():
    from flaskr.db import get_db
    conn = get_db()
    row = conn.execute('SELECT name FROM sqlite_master WHERE type="table" AND name="post"').fetchone()
    assert row is not None
