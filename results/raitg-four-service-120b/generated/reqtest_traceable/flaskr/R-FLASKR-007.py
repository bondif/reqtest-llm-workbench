import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_login_form_served():
    """
    Verify that the login form is served at GET /auth/login.

    Expected behavior (from requirement):
    - The endpoint must respond with a successful 2xx status code.
    - The response body should contain an HTML <form> element representing the login form.
    """
    url = f"{BASE_URL}/auth/login"
    response = requests.get(url, timeout=TIMEOUT)

    # Assert that the response status code is a documented success code.
    # No OpenAPI spec is provided, so we accept any 2xx code.
    assert 200 <= response.status_code < 300, f"Unexpected status code: {response.status_code}"

    # Assert that the response contains an HTML form.
    # This is derived from the requirement that a login form is served.
    # If the service returns a non-HTML representation (e.g., JSON), this assertion will fail.
    assert "<form" in response.text.lower(), "Response does not contain an HTML <form> element"
