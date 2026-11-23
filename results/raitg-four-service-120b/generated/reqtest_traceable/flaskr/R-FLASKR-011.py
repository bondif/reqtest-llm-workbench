import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_logout_clears_session_and_redirects():
    """
    The system shall clear the session and redirect to / on GET /auth/logout.
    """
    # Prepare a session with a dummy authentication cookie.
    session = requests.Session()
    # The name of the session cookie is assumed to be 'sessionid' (common convention).
    # If the service uses a different name, this part may need adjustment.
    session.cookies.set("sessionid", "dummy-value", domain="127.0.0.1", path="/")

    # Ensure the cookie is present before the logout request.
    assert any(c.name == "sessionid" for c in session.cookies), "Precondition failed: session cookie not set"

    # Perform the logout request.
    response = session.get(f"{BASE_URL}/auth/logout", timeout=TIMEOUT, allow_redirects=False)

    # 1. Assert that the response is a redirect (any 3xx status code is acceptable).
    assert 300 <= response.status_code < 400, f"Expected a 3xx redirect, got {response.status_code}"

    # 2. Assert that the Location header points to the root path '/'.
    location = response.headers.get("Location")
    assert location is not None, "Redirect response missing 'Location' header"
    # Accept absolute URLs or relative paths that resolve to '/'.
    assert location.rstrip("/") == "" or location.rstrip("/") == "/", f"Redirect location should be '/', got '{location}'"

    # 3. Assert that the session cookie has been cleared.
    # The server should send a Set-Cookie header that expires the cookie or sets Max-Age=0.
    set_cookie_headers = response.headers.getlist("Set-Cookie") if hasattr(response.headers, "getlist") else \
        [h for k, h in response.headers.items() if k.lower() == "set-cookie"]
    # Look for a directive that clears the 'sessionid' cookie.
    cleared = False
    for header in set_cookie_headers:
        if header.lower().startswith("sessionid="):
            # Check for expiration or max-age directives indicating removal.
            if "expires=Thu, 01 Jan 1970" in header or "max-age=0" in header.lower():
                cleared = True
                break
    assert cleared, "Expected 'sessionid' cookie to be cleared via Set-Cookie header"

    # 4. Verify that the session object's cookie jar no longer contains the session cookie.
    assert not any(c.name == "sessionid" for c in session.cookies), "Session cookie still present after logout"
