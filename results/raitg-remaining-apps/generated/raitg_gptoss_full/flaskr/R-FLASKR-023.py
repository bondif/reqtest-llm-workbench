import os, tempfile, sqlite3
from flaskr import create_app

# Create a temporary database file
fd, db_path = tempfile.mkstemp()
os.close(fd)

# Instantiate the Flask app with the temp database
app = create_app({'TESTING': True, 'DATABASE': db_path})
runner = app.test_cli_runner()

# Invoke the init-db CLI command
result = runner.invoke(['init-db'])
assert result.exit_code == 0
assert "Initialized the database." in result.output

# Verify that the tables 'user' and 'post' exist
conn = sqlite3.connect(db_path)
cur = conn.cursor()
cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = sorted([row[0] for row in cur.fetchall()])
assert tables == ['post', 'user']
conn.close()

import os, tempfile, sqlite3
from flaskr import create_app

# Create a temporary database file
fd, db_path = tempfile.mkstemp()
os.close(fd)

# Instantiate the Flask app with the temp database
app = create_app({'TESTING': True, 'DATABASE': db_path})

# Attempt to insert into the 'user' table before running init-db
conn = sqlite3.connect(db_path)
cur = conn.cursor()
try:
    cur.execute("INSERT INTO user (username, password) VALUES (?, ?)", ('alice', 'secret'))
    conn.commit()
    assert False, "Expected OperationalError due to missing table"
except sqlite3.OperationalError as e:
    assert "no such table: user" in str(e)
finally:
    conn.close()

import os, tempfile, sqlite3
from flaskr import create_app

# Create a temporary database file
fd, db_path = tempfile.mkstemp()
os.close(fd)

# Instantiate the Flask app with the temp database
app = create_app({'TESTING': True, 'DATABASE': db_path})
runner = app.test_cli_runner()
runner.invoke(['init-db'])

# Verify the columns of the 'user' table
conn = sqlite3.connect(db_path)
cur = conn.cursor()
cur.execute("PRAGMA table_info(user)")
user_cols = [row[1] for row in cur.fetchall()]
assert user_cols == ['id', 'username', 'password']

# Verify the columns of the 'post' table
cur.execute("PRAGMA table_info(post)")
post_cols = [row[1] for row in cur.fetchall()]
assert post_cols == ['id', 'title', 'body', 'created', 'author_id']
conn.close()
