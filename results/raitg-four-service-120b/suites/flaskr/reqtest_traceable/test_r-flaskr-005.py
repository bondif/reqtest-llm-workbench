import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
REGISTER_ENDPOINT = f"{BASE_URL}/auth/register"
TIMEOUT = 20  # seconds


def test_register_missing_password_returns_error():
    """
    The system shall render the register form with an error message when POST /auth/register omits the password.
    Since the OpenAPI spec does not document the exact response, we assert that the response indicates a client error.
    """
    # Prepare payload without the 'password' field
    payload = {
        "username": "testuser123",
        "email": "testuser123@example.com"
        # password is intentionally omitted
    }

    response = requests.post(REGISTER_ENDPOINT, json=payload, timeout=TIMEOUT)

    # Expect a client error (4xx). The exact status code is not specified in the requirement.
    assert 400 <= response.status_code < 500, (
        f"Expected a 4xx client error when password is omitted, got {response.status_code}"
    )

    # The requirement mentions an error message, but does not specify its content.
    # We assert that the response body is non‑empty, indicating some feedback was provided.
    # If the service returns a structured error (e.g., JSON with an 'error' field), further assertions could be added.
    assert response.text.strip(), "Expected a non‑empty error message in the response body"
