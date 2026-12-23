import os
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

# Environment variables for authentication credentials.
# These should be set in the test environment if the service requires authentication.
AUTH_USER = os.getenv("AUTH_USER")
AUTH_PASS = os.getenv("AUTH_PASS")

@pytest.mark.skipif(
    not (AUTH_USER and AUTH_PASS),
    reason="Authentication credentials not provided; skipping authenticated test."
)
def test_create_post_form_authenticated():
    """
    Verify that an authenticated user receives the create-post form at GET /create.
    """
    url = f"{BASE_URL}/create"
    # Use HTTP Basic Auth; adjust if the service uses a different method.
    response = requests.get(url, auth=(AUTH_USER, AUTH_PASS), timeout=TIMEOUT)

    # The service should return a successful 2xx status code for authenticated users.
    assert 200 <= response.status_code < 300, (
        f"Expected 2xx status code for authenticated request, got {response.status_code}"
    )

    # The response should be an HTML document containing a form.
    content_type = response.headers.get("Content-Type", "")
    assert "text/html" in content_type, (
        f"Expected 'text/html' Content-Type, got '{content_type}'"
    )

    # Check that the response body contains a <form> element.
    assert "<form" in response.text.lower(), (
        "Response body does not contain a <form> element."
    )


def test_create_post_form_unauthenticated():
    """
    Verify that an unauthenticated user does not receive the create-post form.
    The service should respond with a 401 Unauthorized or 403 Forbidden status code.
    """
    url = f"{BASE_URL}/create"
    response = requests.get(url, timeout=TIMEOUT)

    # The service should not allow unauthenticated access; expect 401 or 403.
    assert response.status_code in (401, 403), (
        f"Expected 401 or 403 for unauthenticated request, got {response.status_code}"
    )

    # Optionally, the response may contain a message indicating authentication is required.
    # This check is optional and can be commented out if the service does not provide such a message.
    # assert "authentication" in response.text.lower(), (
    #     "Unauthenticated response does not mention authentication."
    # )
