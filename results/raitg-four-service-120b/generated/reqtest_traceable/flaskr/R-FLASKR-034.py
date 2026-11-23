import pytest
import requests
from http import HTTPStatus

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_session_cookie_is_signed():
    """
    Requirement: The system shall sign session cookies with the SECRET_KEY loaded from application config.

    This test verifies that a session cookie is set and that its value appears to be signed.
    The exact signing format is not documented, so we make a minimal, reasonable check:
    - a cookie named "session" is present
    - the cookie value contains a period ('.'), which is typical for signed cookie formats
      (e.g., itsdangerous or Django's signed cookie format).

    If the implementation does not set a session cookie or the cookie value lacks a signature
    delimiter, the test will fail, indicating a potential violation of the requirement.
    """
    # Perform a simple GET request to obtain any session cookie that the service may set.
    response = requests.get(BASE_URL, timeout=TIMEOUT)

    # Accept any successful 2xx response as per the OpenAPI spec (which is empty, so we accept any 2xx).
    assert response.status_code >= HTTPStatus.OK and response.status_code < HTTPStatus.MULTIPLE_CHOICES, (
        f"Expected a successful 2xx response, got {response.status_code}"
    )

    # Extract cookies from the response.
    cookies = response.cookies

    # Assert that a cookie named "session" is present.
    assert "session" in cookies, "Session cookie named 'session' was not set in the response."

    session_value = cookies.get("session")
    # Uncertainty: the exact signing format is not specified. We assume a dot separator is used.
    # If the implementation uses a different format, adjust the assertion accordingly.
    assert "." in session_value, (
        "Session cookie does not appear to be signed (expected a '.' in the value)."
    )
