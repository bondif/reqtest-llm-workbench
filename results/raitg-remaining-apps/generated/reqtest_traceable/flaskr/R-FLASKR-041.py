import os
import sqlite3
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_service_is_up():
    """Verify that the service is reachable."""
    response = requests.get(BASE_URL, timeout=20)
    assert 200 <= response.status_code < 300, f"Service not reachable, status code {response.status_code}"

def test_database_file_exists():
    """The system shall persist data in a sqlite3 database file named flaskr.sqlite by default."""
    db_path = "flaskr.sqlite"
    assert os.path.isfile(db_path), f"Database file {db_path} does not exist"

def test_database_is_sqlite_and_has_tables():
    """Check that the database contains tables for users and posts."""
    db_path = "flaskr.sqlite"
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = {row[0] for row in cursor.fetchall()}
    # The requirement states that users and posts should be persisted.
    # We assume tables named 'users' and 'posts' exist, but this is an assumption.
    # If the actual table names differ, this test may fail even if persistence works.
    # This is a point of uncertainty.
    assert 'users' in tables, "Table 'users' not found in database"
    assert 'posts' in tables, "Table 'posts' not found in database"
    conn.close()
