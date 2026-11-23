import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

@pytest.fixture(scope="session")
def session():
    """Create a session for reuse across tests."""
    with requests.Session() as s:
        yield s

def test_incorrect_username_error(session):
    """
    Verify that the system returns an error message containing
    'Incorrect username.' when a non‑existent username is supplied.

    Note:
    - The OpenAPI specification provided is empty, so the exact
      endpoint path, HTTP method, and request format are not documented.
      This test assumes a typical login endpoint at '/login' using POST
      with a JSON payload containing a 'username' field.
    - Adjust `url`, `method`, and payload as needed to match the actual API.
    """
    # Uncertain endpoint and method due to missing OpenAPI spec
    url = f"{BASE_URL}/login"  # <-- adjust if the real endpoint differs
    payload = {
        "username": "nonexistent_user_12345",  # unique test data
        "password": "irrelevant_password"
    }

    # Perform the request (assumed POST with JSON body)
    response = session.post(url, json=payload, timeout=TIMEOUT)

    # The requirement only mandates the presence of the error message,
    # not a specific status code. We therefore assert that the response
    # body contains the expected text.
    assert "Incorrect username." in response.text, (
        f"Expected error message not found. Response body: {response.text!r}"
    )
