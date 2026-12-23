from flaskr import create_app
import tempfile, os, sqlite3
from click.testing import CliRunner

# Positive test: init-db closes existing connection
fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
runner = app.test_cli_runner()

# Open a connection and keep it open
conn = sqlite3.connect(db_path)
# Run init-db
result = runner.invoke(args=['init-db'])
assert result.exit_code == 0
# After init-db, old connection should be closed
try:
    conn.execute('SELECT 1')
    assert False, "Connection should be closed"
except sqlite3.ProgrammingError:
    pass
# Verify new schema exists
new_conn = sqlite3.connect(db_path)
cur = new_conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='post'")
assert cur.fetchone() is not None
new_conn.close()
conn.close()

from flaskr import create_app
import tempfile, os
from click.testing import CliRunner

# Negative test: init-db fails when database path is a directory
tmp_dir = tempfile.mkdtemp()
db_path = os.path.join(tmp_dir, 'db.sqlite')
# Ensure db_path is a directory
os.makedirs(db_path, exist_ok=True)
app = create_app({'TESTING': True, 'DATABASE': db_path})
runner = app.test_cli_runner()
result = runner.invoke(args=['init-db'])
assert result.exit_code != 0
assert "unable to open database file" in result.output.lower()
# Ensure no database file created
assert not os.path.exists(db_path)

from flaskr import create_app
import tempfile, os, sqlite3
from click.testing import CliRunner

# Boundary test: init-db creates empty 'post' table
fd, db_path = tempfile.mkstemp(); os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
runner = app.test_cli_runner()
result = runner.invoke(args=['init-db'])
assert result.exit_code == 0
conn = sqlite3.connect(db_path)
cur = conn.execute("SELECT COUNT(*) FROM post")
count = cur.fetchone()[0]
assert count == 0
conn.close()
