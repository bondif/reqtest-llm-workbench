import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def register_user(username: str, password: str = "password123") -> requests.Response:
    """Send a POST request to register a user."""
    payload = {"username": username, "password": password}
    return requests.post(f"{BASE_URL}/auth/register", json=payload, timeout=20)

@pytest.fixture
def unique_username() -> str:
    """Generate a unique username for testing."""
    return f"user_{uuid.uuid4().hex[:8]}"

def test_register_duplicate_username(unique_username: str) -> None:
    """
    The system shall render an error message when POST /auth/register is called
    with a username already present in the users table.
    """
    # First registration should succeed (any documented 2xx status code is acceptable)
    resp1 = register_user(unique_username)
    assert 200 <= resp1.status_code < 300, (
        f"Initial registration failed: {resp1.status_code} {resp1.text}"
    )

    # Second registration with the same username should fail
    resp2 = register_user(unique_username)

    # Accept any non-2xx status code as an error response
    assert not (200 <= resp2.status_code < 300), (
        f"Duplicate registration succeeded unexpectedly: {resp2.status_code} {resp2.text}"
    )

    # Verify that an error message is returned
    try:
        data = resp2.json()
    except ValueError:
        data = {}

    # Common keys for error messages in JSON responses
    error_msg = None
    if isinstance(data, dict):
        error_msg = data.get("detail") or data.get("message") or data.get("error")

    # Fallback to raw text if JSON does not contain a clear error key
    if not error_msg:
        error_msg = resp2.text.strip()

    assert error_msg, "Error message not returned for duplicate username"
