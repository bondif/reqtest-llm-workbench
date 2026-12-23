import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

@pytest.fixture
def session():
    """Return a requests.Session with a fresh cookie jar."""
    return requests.Session()

def test_authenticated_session_populates_g_user(session):
    """
    Test that after authenticating, the session cookie is set and subsequent
    requests return the authenticated user's information, implying that
    flask.g.user is populated on each request.

    Assumptions:
    - The service exposes a /register endpoint that accepts POST with JSON
      containing 'username' and 'password' and returns 201 on success.
    - The service exposes a /login endpoint that accepts POST with JSON
      containing 'username' and 'password' and returns 200 on success,
      setting a session cookie.
    - The service exposes a /me endpoint that returns the current user's
      information as JSON and requires authentication.
    """
    # Generate unique test user credentials
    unique_id = uuid.uuid4().hex[:8]
    username = f"testuser_{unique_id}"
    password = "TestPass123!"

    # Register the new user
    register_url = f"{BASE_URL}/register"
    register_payload = {"username": username, "password": password}
    register_resp = session.post(
        register_url,
        json=register_payload,
        timeout=TIMEOUT
    )
    assert register_resp.status_code == 201, (
        f"Expected 201 Created on registration, got {register_resp.status_code}"
    )

    # Log in with the new user credentials
    login_url = f"{BASE_URL}/login"
    login_payload = {"username": username, "password": password}
    login_resp = session.post(
        login_url,
        json=login_payload,
        timeout=TIMEOUT
    )
    assert login_resp.status_code == 200, (
        f"Expected 200 OK on login, got {login_resp.status_code}"
    )

    # After login, make a request that requires authentication
    me_url = f"{BASE_URL}/me"
    me_resp = session.get(me_url, timeout=TIMEOUT)
    assert me_resp.status_code == 200, (
        f"Expected 200 OK on /me, got {me_resp.status_code}"
    )

    # Verify that the returned user data matches the authenticated user
    me_data = me_resp.json()
    assert isinstance(me_data, dict), "Response from /me should be a JSON object"
    assert me_data.get("username") == username, (
        f"Expected username '{username}' in /me response, got '{me_data.get('username')}'"
    )

    # Optional: Verify that the session cookie is present
    # (This indirectly confirms that the session is maintained across requests)
    assert session.cookies, "Session cookies should be set after login"

    # The presence of user data in the /me response indicates that flask.g.user
    # was populated during the request handling. If g.user were not set, the
    # /me endpoint would likely return an error or anonymous user data.
