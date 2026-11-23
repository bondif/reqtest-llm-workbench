from flaskr import create_app
import tempfile, os, sqlite3
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
runner = app.test_cli_runner()
result = runner.invoke(args=['init-db'])
assert result.exit_code == 0
conn = sqlite3.connect(db_path)
cur = conn.cursor()
cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = {row[0] for row in cur.fetchall()}
assert tables == {"user", "post"}
conn.close()
os.unlink(db_path)

from flaskr import create_app
import tempfile, os
tmp_dir = tempfile.mkdtemp()
app = create_app({'TESTING': True, 'DATABASE': tmp_dir})
runner = app.test_cli_runner()
result = runner.invoke(args=['init-db'])
assert result.exit_code != 0
assert "error" in result.output.lower() or "failed" in result.output.lower()
os.rmdir(tmp_dir)

from flaskr import create_app
import tempfile, os, sqlite3
fd, db_path = tempfile.mkstemp()
os.close(fd)
conn = sqlite3.connect(db_path)
cur = conn.cursor()
cur.execute("CREATE TABLE user (id INTEGER PRIMARY KEY, username TEXT NOT NULL)")
conn.commit()
conn.close()
app = create_app({'TESTING': True, 'DATABASE': db_path})
runner = app.test_cli_runner()
result = runner.invoke(args=['init-db'])
assert result.exit_code == 0
conn = sqlite3.connect(db_path)
cur = conn.cursor()
cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = {row[0] for row in cur.fetchall()}
assert tables == {"user", "post"}
conn.close()
os.unlink(db_path)
