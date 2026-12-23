import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_session_cookie_http_only():
    """
    Test that the system sets HttpOnly on the session cookie.
    """
    # The OpenAPI specification does not document the endpoint that sets the session cookie.
    # We assume that accessing the root endpoint ("/") will trigger the server to set a session cookie.
    # If the service uses a different endpoint for authentication, this test may need to be adjusted.
    session = requests.Session()
    try:
        response = session.get(f"{BASE_URL}/", timeout=20)
    except requests.RequestException as e:
        pytest.fail(f"Request to {BASE_URL}/ failed: {e}")

    # Accept any 2xx status code as a successful response
    assert 200 <= response.status_code < 300, f"Unexpected status code: {response.status_code}"

    # Verify that at least one cookie was set by the server
    cookies = session.cookies
    assert len(cookies) > 0, "No cookies were set by the server"

    # Check that at least one cookie has the HttpOnly flag set
    http_only_found = False
    for cookie in cookies:
        # The 'rest' dictionary contains flags like 'HttpOnly'
        if cookie.rest.get("HttpOnly"):
            http_only_found = True
            break

    assert http_only_found, "No HttpOnly flag found on any cookie"
