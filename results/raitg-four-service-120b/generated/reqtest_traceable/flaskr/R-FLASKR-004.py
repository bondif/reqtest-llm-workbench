import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


@pytest.fixture(scope="module")
def session():
    """Create a session for reuse across tests."""
    with requests.Session() as s:
        yield s


def test_register_missing_username(session):
    """
    The system shall render the register form with an error message when POST /auth/register
    omits the username.
    """
    url = f"{BASE_URL}/auth/register"

    # Provide other required fields (example values); omit 'username' deliberately.
    payload = {
        "password": "StrongP@ssw0rd!",
        "email": "test@example.com"
        # 'username' is intentionally omitted
    }

    response = session.post(url, json=payload, timeout=TIMEOUT)

    # Assert that the response is not a successful 2xx code.
    # The OpenAPI spec does not document success codes for this endpoint,
    # so we accept any non-2xx status as indicating a validation failure.
    assert not (200 <= response.status_code < 300), (
        f"Expected a non-2xx response when username is omitted, got {response.status_code}"
    )

    # The exact error message is not documented; we check that the response body
    # mentions the missing 'username' in some form (case‑insensitive).
    # This is a best‑effort assertion based on the requirement.
    response_text = response.text.lower()
    assert "username" in response_text, (
        "Response does not contain an indication that the username is missing."
    )
