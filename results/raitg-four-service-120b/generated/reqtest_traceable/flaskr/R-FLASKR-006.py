import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
REGISTER_ENDPOINT = f"{BASE_URL}/auth/register"
TIMEOUT = 20  # seconds


def _register_user(username: str, password: str):
    """Helper to register a user and return the response."""
    payload = {"username": username, "password": password}
    return requests.post(REGISTER_ENDPOINT, json=payload, timeout=TIMEOUT)


def test_register_duplicate_username_returns_error():
    """
    The system shall render an error message when POST /auth/register is called
    with a username already present in the users table.
    """
    # Use a unique username for this test run
    test_username = "pytest_user_uniq_12345"
    test_password = "SecurePass!123"

    # First registration should succeed (any 2xx response is acceptable)
    first_resp = _register_user(test_username, test_password)
    assert 200 <= first_resp.status_code < 300, (
        f"Expected first registration to succeed with a 2xx status, got {first_resp.status_code}"
    )

    # Second registration with the same username should produce an error
    second_resp = _register_user(test_username, test_password)

    # Requirement: render an error message → expect a non‑2xx status code
    assert not (200 <= second_resp.status_code < 300), (
        f"Expected duplicate registration to fail, but got status {second_resp.status_code}"
    )

    # The response should contain an error indication.
    # The exact schema is not documented, so we check for common patterns.
    try:
        data = second_resp.json()
        # Look for typical error fields; adjust as needed for the actual API.
        error_present = any(
            key.lower() in ("error", "message", "detail")
            for key in data.keys()
        )
        assert error_present, "Response JSON does not contain an obvious error field"
    except ValueError:
        # If response is not JSON, ensure the body is non‑empty text.
        assert second_resp.text.strip(), "Error response body is empty"

    # Note: The exact status code and error field name are not specified in the
    # OpenAPI document, so the test asserts the presence of an error indication
    # without assuming a particular code or schema.
