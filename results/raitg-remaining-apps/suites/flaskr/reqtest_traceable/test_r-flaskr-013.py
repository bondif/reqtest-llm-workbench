import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
# Use a unique test ID that is unlikely to exist in the system.
TEST_ID = "123456789"

def test_anonymous_user_redirect_to_login():
    """
    Verify that an anonymous user attempting to GET /<id>/update is redirected to /auth/login.
    """
    url = f"{BASE_URL}/{TEST_ID}/update"
    # Do not follow redirects automatically so we can inspect the redirect response.
    response = requests.get(url, allow_redirects=False, timeout=20)

    # The system should respond with a 3xx redirect status code.
    assert 300 <= response.status_code < 400, (
        f"Expected a 3xx redirect status code, got {response.status_code}"
    )

    # The redirect location should point to the login page.
    # The exact status code (e.g., 302, 307) may vary; we accept any 3xx.
    # The Location header may be absolute or relative; we check the trailing path.
    assert "Location" in response.headers, "Redirect response missing 'Location' header"
    location = response.headers["Location"]
    assert location.endswith("/auth/login"), (
        f"Redirect location should end with '/auth/login', got '{location}'"
    )
    # Optional: ensure the redirect URL is not empty.
    assert location, "Redirect location is empty"

    # Note: We do not assert the response body content, as the requirement only specifies the redirect behavior.
