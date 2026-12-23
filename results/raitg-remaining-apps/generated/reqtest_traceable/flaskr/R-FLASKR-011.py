import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

@pytest.mark.timeout(30)
def test_logout_clears_session_and_redirects():
    """
    Test that a GET request to /auth/logout clears the session and redirects to the root path.
    """
    # Create a session and set a dummy session cookie to simulate an authenticated user.
    session = requests.Session()
    # The cookie name used by the application is unknown; we use a common name.
    session.cookies.set("sessionid", "dummy")

    # Perform the logout request without following redirects to capture the redirect response.
    logout_url = f"{BASE_URL}/auth/logout"
    response = session.get(logout_url, timeout=20, allow_redirects=False)

    # The response should be a redirect (any 3xx status code is acceptable).
    assert 300 <= response.status_code < 400, (
        f"Expected a 3xx redirect status code, got {response.status_code}"
    )

    # The redirect location should be the root path.
    location = response.headers.get("Location")
    assert location == "/", f"Expected redirect to '/', got '{location}'"

    # After logout, the session cookie should be cleared.
    # We check that the cookie jar is empty; if the application uses a different cookie name,
    # this assertion will fail, indicating that the session was not properly cleared.
    assert len(session.cookies) == 0, (
        f"Expected session cookies to be cleared after logout, but found: {session.cookies}"
    )
    # Note: If the application sets a new cookie with a different name during logout,
    # this test will fail, which is appropriate because the requirement specifies that
    # the session must be cleared.
