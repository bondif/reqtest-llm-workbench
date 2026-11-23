import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
LOGIN_ENDPOINT = "/login"  # Uncertainty: actual login path may differ; adjust if needed.
TIMEOUT = 20  # seconds


@pytest.fixture(scope="session")
def session():
    """Create a requests session for reuse across tests."""
    with requests.Session() as s:
        yield s


def test_incorrect_password_error(session):
    """
    Verify that the system returns an 'Incorrect password.' error message
    when the supplied password does not match the stored hash.

    The test assumes a login endpoint that accepts a JSON payload with
    'username' and 'password' fields. Adjust LOGIN_ENDPOINT and payload
    structure if the actual API differs.
    """
    # Unique test data – using a username that is expected to exist.
    # If the service provides a registration endpoint, consider creating
    # a user here before attempting the login with a wrong password.
    payload = {
        "username": "testuser",      # Uncertainty: ensure this user exists in the test environment.
        "password": "wrong_password"  # Deliberately incorrect password.
    }

    url = f"{BASE_URL}{LOGIN_ENDPOINT}"
    try:
        response = session.post(url, json=payload, timeout=TIMEOUT)
    except requests.RequestException as exc:
        pytest.fail(f"Request to {url} failed: {exc}")

    # The service should indicate a failure; accept any 4xx status code.
    assert 400 <= response.status_code < 500, (
        f"Expected a client error status code (4xx) for incorrect password, "
        f"got {response.status_code}"
    )

    # The response body must contain the exact error message.
    # The content may be JSON or plain text; handle both.
    if response.headers.get("Content-Type", "").startswith("application/json"):
        try:
            data = response.json()
        except ValueError:
            pytest.fail("Response claimed to be JSON but could not be parsed.")
        # Look for the error message in typical fields.
        error_message = (
            data.get("error")
            or data.get("message")
            or data.get("detail")
            or ""
        )
    else:
        error_message = response.text

    assert "Incorrect password." in error_message, (
        f"Expected error message 'Incorrect password.' not found in response: {error_message!r}"
    )
