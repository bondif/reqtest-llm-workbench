import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def is_success_status(code: int) -> bool:
    """Return True if the HTTP status code is a documented successful 2xx code.

    The OpenAPI spec does not list any responses for this operation, so we accept any 2xx.
    """
    return 200 <= code < 300


def test_get_registration_form():
    """
    Verify that the registration form is served at GET /auth/register.

    Expected behavior (from requirement):
    - The endpoint must be reachable.
    - It must return a successful 2xx response.
    - The response body should contain something (non‑empty), indicating a form is being served.

    Uncertainty:
    - The exact content type (e.g., text/html) and form structure are not documented in the OpenAPI spec,
      so we only assert that the body is non‑empty.
    """
    url = f"{BASE_URL}/auth/register"
    response = requests.get(url, timeout=TIMEOUT)

    # Assert that the response status code indicates success (any 2xx).
    assert is_success_status(response.status_code), f"Expected a 2xx status code, got {response.status_code}"

    # Assert that the response body is not empty.
    assert response.content, "Response body is empty; expected registration form content"
