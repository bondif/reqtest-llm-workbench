import subprocess
import sqlite3
import os
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def find_db_file():
    """
    Attempt to locate the SQLite database file used by the Flask application.
    Common default locations are 'app.db' in the project root or 'instance/app.db'.
    """
    candidates = ["app.db", "instance/app.db"]
    for path in candidates:
        if os.path.exists(path):
            return path
    raise FileNotFoundError(
        f"SQLite database file not found. Expected one of: {', '.join(candidates)}"
    )

def tables_exist(db_path, tables):
    """
    Check that all specified tables exist in the SQLite database.
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    existing = {row[0] for row in cursor.fetchall()}
    conn.close()
    return all(table in existing for table in tables)

def test_init_db_creates_users_and_post_tables():
    """
    The system shall create the users and post tables when the flask init-db CLI command is invoked.
    """
    # Run the Flask CLI command to initialize the database
    result = subprocess.run(
        ["flask", "init-db"],
        capture_output=True,
        text=True,
    )
    # Assert that the command succeeded
    assert result.returncode == 0, f"flask init-db failed: {result.stderr}"

    # Locate the database file
    db_path = find_db_file()

    # Assert that the required tables exist
    assert tables_exist(db_path, ["users", "post"]), f"Required tables not found in {db_path}"

    # Sanity check: service reachable (no assertion on status code to avoid undocumented behavior)
    try:
        requests.get(BASE_URL, timeout=20)
    except requests.RequestException as e:
        pytest.fail(f"Service not reachable: {e}")
