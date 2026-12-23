import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_anonymous_user_redirects_to_login_on_delete():
    """
    The system shall redirect anonymous users to /auth/login when they POST /<id>/delete.
    """
    # Generate a unique identifier for the delete endpoint
    resource_id = str(uuid.uuid4())
    delete_url = f"{BASE_URL}/{resource_id}/delete"

    # Perform the POST request without any authentication headers
    response = requests.post(
        delete_url,
        allow_redirects=False,
        timeout=TIMEOUT,
    )

    # Assert that the response is a redirect (any 3xx status code)
    assert 300 <= response.status_code < 400, (
        f"Expected a redirect status code (3xx), got {response.status_code}"
    )

    # Assert that a Location header is present
    location = response.headers.get("Location")
    assert location is not None, "Redirect response missing 'Location' header"

    # The redirect should point to the login page. The header may be absolute or relative.
    # We accept either form as long as the path ends with '/auth/login'.
    # Note: If the service uses a different redirect path, this test will fail.
    assert location.endswith("/auth/login"), (
        f"Redirect location should end with '/auth/login', got '{location}'"
    )

    # Ensure that the response is not a successful 2xx status code
    assert not (200 <= response.status_code < 300), (
        f"Expected a redirect, but received a successful status code {response.status_code}"
    )
