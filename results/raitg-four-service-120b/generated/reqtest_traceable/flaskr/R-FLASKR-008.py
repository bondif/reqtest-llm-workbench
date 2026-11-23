import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
LOGIN_ENDPOINT = f"{BASE_URL}/auth/login"
TIMEOUT = 20  # seconds

@pytest.fixture
def valid_credentials():
    """
    Provide a unique set of credentials that are expected to be valid
    for the test environment. Adjust these values to match the
    test database or fixture data used by the service.
    """
    return {
        "username": "testuser_unique_123",
        "password": "TestPass!@#456"
    }

def test_login_sets_session_and_redirects(valid_credentials):
    """
    Requirement:
    The system shall set session['user_id'] and redirect to / when POST /auth/login
    receives a matching username and password.

    Assertions:
    1. The response is a redirect (any 3xx status code documented as a successful redirect).
    2. The 'Location' header of the response points to '/'.
    3. A session cookie is set (the exact cookie name is not documented; we check that
       at least one cookie is present, which is the typical way sessions are conveyed).
    """
    # Send POST request with JSON payload; adjust content type if the service expects form data.
    response = requests.post(
        LOGIN_ENDPOINT,
        json=valid_credentials,
        timeout=TIMEOUT,
        allow_redirects=False  # we want to inspect the raw redirect response
    )

    # 1. Assert that the response is a redirect (any 3xx code)
    assert 300 <= response.status_code < 400, (
        f"Expected a redirect status code (3xx), got {response.status_code}"
    )

    # 2. Assert that the redirect location is exactly '/' as required.
    location = response.headers.get("Location")
    assert location == "/", (
        f"Expected redirect Location header to be '/', got '{location}'"
    )

    # 3. Assert that a session cookie is set.
    # The specification does not document the cookie name; we therefore check that
    # at least one cookie is present in the response.
    # If the service uses a different mechanism (e.g., token in body), this assertion
    # may need to be adapted.
    assert response.cookies, "Expected at least one cookie to be set for the session"

    # Optional deeper check (commented out because cookie name is uncertain):
    # session_cookie = response.cookies.get("session")
    # assert session_cookie is not None, "Expected a 'session' cookie to be set"
    # # If the service encodes user_id in the cookie value, further decoding would be needed. 
    # # This is left as a comment because the exact format is not documented.
