import os
import sqlite3
from click.testing import CliRunner
from flaskr import cli

# Setup: ensure test.db does not exist
db_path = 'test_positive.db'
if os.path.exists(db_path):
    os.remove(db_path)
os.environ['DATABASE'] = db_path

runner = CliRunner()
result = runner.invoke(cli.init_db)
assert result.exit_code == 0, f"CLI exited with {result.exit_code}: {result.output}"

# Verify tables
conn = sqlite3.connect(db_path)
cursor = conn.cursor()
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [row[0] for row in cursor.fetchall()]
assert 'users' in tables, "users table not found"
assert 'post' in tables, "post table not found"
conn.close()

# Cleanup
os.remove(db_path)

import os
import stat
from click.testing import CliRunner
from flaskr import cli

db_path = 'test_negative.db'
# Create an empty file
with open(db_path, 'w') as f:
    f.write('')
# Make it read-only
os.chmod(db_path, stat.S_IREAD)

os.environ['DATABASE'] = db_path

runner = CliRunner()
result = runner.invoke(cli.init_db)
# Expect non-zero exit code
assert result.exit_code != 0, f"Expected failure, got exit code {result.exit_code}"
# Optionally check output contains error
assert 'error' in result.output.lower() or 'failed' in result.output.lower(), "Expected error message"

# Cleanup: make writable again to delete
os.chmod(db_path, stat.S_IWRITE)
os.remove(db_path)

import os
import sqlite3
from click.testing import CliRunner
from flaskr import cli

db_path = 'test_boundary.db'
# Create an empty file
with open(db_path, 'w') as f:
    f.write('')
os.environ['DATABASE'] = db_path

runner = CliRunner()
result = runner.invoke(cli.init_db)
assert result.exit_code == 0, f"CLI exited with {result.exit_code}: {result.output}"

# Verify tables
conn = sqlite3.connect(db_path)
cursor = conn.cursor()
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [row[0] for row in cursor.fetchall()]
assert 'users' in tables, "users table not found"
assert 'post' in tables, "post table not found"
conn.close()

# Cleanup
os.remove(db_path)
