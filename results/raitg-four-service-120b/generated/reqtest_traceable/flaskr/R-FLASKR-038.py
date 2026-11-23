import os
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def _get_auth_headers():
    """
    Retrieve authentication headers for the test.

    The authentication mechanism is not specified in the requirement or the
    OpenAPI spec.  This helper looks for an environment variable that provides
    a bearer token.  If the variable is not set, the test will be skipped.
    """
    token = os.getenv("CREATE_POST_AUTH_TOKEN")
    if not token:
        pytest.skip("Authentication token not provided via CREATE_POST_AUTH_TOKEN")
    return {"Authorization": f"Bearer {token}"}


def test_get_create_post_form_authenticated_user():
    """
    Verify that an authenticated user can retrieve the create‑post form via GET /create.

    Expected behavior (derived from the requirement):
    - The request must be made with authentication credentials.
    - The response must have a successful 2xx status code (any documented success code).
    - The response body should contain an HTML <form> element, indicating that a form is served.
    """
    url = f"{BASE_URL}/create"
    headers = _get_auth_headers()

    response = requests.get(url, headers=headers, timeout=TIMEOUT)

    # Assert that the response status code indicates success (any 2xx).
    assert 200 <= response.status_code < 300, f"Expected 2xx status, got {response.status_code}"

    # Assert that the response body appears to contain an HTML form.
    # This is based on the requirement that the endpoint "serve the create‑post form".
    # If the service returns a non‑HTML representation, this assertion may need adjustment.
    assert "<form" in response.text.lower(), "Response does not contain an HTML <form> element"
