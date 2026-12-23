import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

@pytest.mark.timeout(20)
def test_anonymous_user_redirected_to_login_on_create():
    """
    The system shall redirect anonymous users to /auth/login when they attempt GET /create.
    """
    # Perform the request without authentication and without following redirects
    response = requests.get(
        f"{BASE_URL}/create",
        allow_redirects=False,
        timeout=20
    )

    # The response should be a redirect (any 3xx status code)
    assert 300 <= response.status_code < 400, (
        f"Expected a redirect status code (3xx), got {response.status_code}"
    )

    # The Location header must be present
    location = response.headers.get("Location")
    assert location is not None, "Redirect response missing 'Location' header"

    # The redirect target should contain the login path
    # We accept both absolute and relative URLs, and we allow query parameters after /auth/login
    assert "/auth/login" in location, (
        f"Redirect location does not contain '/auth/login': {location}"
    )

    # Optional: ensure that the redirect is not to an unexpected path
    # For example, it should not redirect to /auth/logout or /auth/register
    assert not any(
        disallowed in location for disallowed in ["/auth/logout", "/auth/register"]
    ), f"Redirect location contains disallowed path: {location}"
