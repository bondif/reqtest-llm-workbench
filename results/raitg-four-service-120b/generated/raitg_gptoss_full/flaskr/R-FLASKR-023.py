import os, tempfile, sqlite3
from flaskr import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
runner = app.test_cli_runner()
result = runner.invoke(args=['init-db'])
assert result.exit_code == 0
assert "Initialized the database." in result.output
conn = sqlite3.connect(db_path)
cur = conn.cursor()
cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = {row[0] for row in cur.fetchall()}
assert 'user' in tables
assert 'post' in tables
conn.close()
os.unlink(db_path)

import os, tempfile, stat, sqlite3
from flaskr import create_app
tmp_dir = tempfile.mkdtemp()
os.chmod(tmp_dir, stat.S_IREAD | stat.S_IEXEC)
db_path = os.path.join(tmp_dir, 'db.sqlite')
app = create_app({'TESTING': True, 'DATABASE': db_path})
runner = app.test_cli_runner()
result = runner.invoke(args=['init-db'])
assert result.exit_code != 0
assert not os.path.exists(db_path)
os.chmod(tmp_dir, stat.S_IWRITE | stat.S_IREAD | stat.S_IEXEC)
os.rmdir(tmp_dir)

import os, tempfile, sqlite3
from flaskr import create_app
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
runner = app.test_cli_runner()
first = runner.invoke(args=['init-db'])
assert first.exit_code == 0
second = runner.invoke(args=['init-db'])
assert second.exit_code == 0
conn = sqlite3.connect(db_path)
cur = conn.cursor()
cur.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name='user'")
assert cur.fetchone()[0] == 1
cur.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name='post'")
assert cur.fetchone()[0] == 1
conn.close()
os.unlink(db_path)
