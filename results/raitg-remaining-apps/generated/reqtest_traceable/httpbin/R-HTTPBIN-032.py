import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

@pytest.mark.timeout(30)
def test_cookies_delete_expire_and_redirect():
    """
    Test that GET /cookies/delete with a cookie name in the query string
    expires that cookie and redirects to /cookies.
    """
    # Create a unique cookie name and value
    cookie_name = f"test_cookie_{uuid.uuid4().hex}"
    cookie_value = "test_value"

    # Use a session to maintain cookies across requests
    session = requests.Session()

    # Set the cookie in the session so it will be sent with the request
    session.cookies.set(cookie_name, cookie_value)

    # Verify the cookie is present before the delete request
    assert session.cookies.get(cookie_name) == cookie_value, (
        f"Cookie {cookie_name} should be set before deletion"
    )

    # Perform the delete request with the cookie name in the query string
    delete_url = f"{BASE_URL}/cookies/delete"
    params = {"name": cookie_name}
    response = session.get(
        delete_url,
        params=params,
        allow_redirects=False,  # capture the redirect response
        timeout=20,
    )

    # The response should be a 3xx redirect
    assert 300 <= response.status_code < 400, (
        f"Expected a 3xx redirect, got {response.status_code}"
    )

    # The redirect location should point to /cookies
    location = response.headers.get("Location")
    assert location is not None, "Redirect response missing 'Location' header"
    # The location may be absolute or relative; we only care that it ends with /cookies
    assert location.rstrip("/").endswith("/cookies"), (
        f"Redirect location should end with '/cookies', got {location}"
    )

    # After the delete request, the cookie should be expired and removed from the session
    # Requests updates the cookie jar based on Set-Cookie headers in the response.
    # If the server correctly expires the cookie, it will no longer be present.
    assert session.cookies.get(cookie_name) is None, (
        f"Cookie {cookie_name} should be expired and removed after delete"
    )

    # Optional: Follow the redirect to /cookies to ensure the cookie remains absent
    # This step is not strictly required by the requirement but provides additional confidence.
    # The redirect may be relative; resolve it against the base URL.
    redirect_url = (
        location
        if location.startswith("http://") or location.startswith("https://")
        else f"{BASE_URL}{location}"
    )
    follow_response = session.get(redirect_url, timeout=20)
    # The cookie should still be absent after following the redirect
    assert session.cookies.get(cookie_name) is None, (
        f"Cookie {cookie_name} should remain absent after following redirect"
    )

    # Clean up: ensure the session is closed
    session.close()
