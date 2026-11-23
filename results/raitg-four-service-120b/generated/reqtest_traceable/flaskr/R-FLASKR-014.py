import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

def test_anonymous_user_redirect_on_delete():
    """
    Requirement: The system shall redirect anonymous users to /auth/login when they POST /<id>/delete.
    """
    # Use a unique identifier for the test; the actual value is not important.
    test_id = "test-delete-12345"
    url = f"{BASE_URL}/{test_id}/delete"

    # Perform the POST request without any authentication credentials.
    response = requests.post(url, timeout=TIMEOUT, allow_redirects=False)

    # Assert that the response is a redirect (any 3xx status code is acceptable).
    assert 300 <= response.status_code < 400, (
        f"Expected a redirect status code (3xx), got {response.status_code}"
    )

    # Assert that the Location header points to the login page.
    location = response.headers.get("Location")
    assert location is not None, "Redirect response missing 'Location' header"
    # The requirement specifies redirection to '/auth/login'. We check that the path ends with that.
    assert location.rstrip("/").endswith("/auth/login"), (
        f"Expected redirect to '/auth/login', got Location header: {location}"
    )
