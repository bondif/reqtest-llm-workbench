import os
import sqlite3

import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
DB_FILENAME = "flaskr.sqlite"
TIMEOUT = 20  # seconds


def _request_root():
    """Perform a simple request to ensure the service is up."""
    try:
        resp = requests.get(BASE_URL, timeout=TIMEOUT)
    except requests.RequestException as exc:
        pytest.fail(f"Could not reach the service at {BASE_URL}: {exc}")
    # The exact status code is not mandated by the requirement;
    # we only need the request to succeed without network errors.
    assert resp.status_code < 400, f"Unexpected status code {resp.status_code}"


def _assert_db_exists():
    """Assert that the default SQLite database file exists."""
    if not os.path.isfile(DB_FILENAME):
        pytest.fail(f"Database file '{DB_FILENAME}' does not exist in the current directory.")
    assert os.path.getsize(DB_FILENAME) > 0, f"Database file '{DB_FILENAME}' is empty."


def _assert_user_and_post_tables():
    """
    Assert that the database contains tables for users and posts.

    The exact table names are not specified in the requirement; we therefore
    look for any tables whose names contain the substrings 'user' and 'post'
    (case‑insensitive). This matches typical Flaskr implementations but does
    not assume a particular naming convention.
    """
    conn = sqlite3.connect(DB_FILENAME)
    try:
        cursor = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table';"
        )
        tables = [row[0].lower() for row in cursor.fetchall()]
    finally:
        conn.close()

    # Look for at least one table that appears to store users
    user_tables = [t for t in tables if "user" in t]
    assert user_tables, (
        "No table with 'user' in its name found in the database. "
        "Expected a table to persist user data."
    )

    # Look for at least one table that appears to store posts
    post_tables = [t for t in tables if "post" in t]
    assert post_tables, (
        "No table with 'post' in its name found in the database. "
        "Expected a table to persist post data."
    )


def test_persistence_of_users_and_posts():
    """
    Verify that the application persists users and posts in a SQLite database
    file named 'flaskr.sqlite' by default.
    """
    # Ensure the service is reachable (uses requests as required)
    _request_root()

    # Verify the default database file exists
    _assert_db_exists()

    # Verify the database contains tables for users and posts
    _assert_user_and_post_tables()
