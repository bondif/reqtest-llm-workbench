import pytest
import requests
import string
import random

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

def random_string(length=8):
    return "".join(random.choices(string.ascii_letters + string.digits, k=length))

@pytest.fixture
def session():
    """Return a requests.Session object with a fresh cookie jar."""
    return requests.Session()

def test_session_user_id_persistence(session):
    """
    Test that session['user_id'] is populated across requests until logout.
    Assumes the following endpoints exist and behave as described:
        POST /login   - accepts JSON {"username": "...", "password": "..."}
        POST /logout  - logs out the current session
        GET  /session - returns JSON containing "user_id" when logged in
    """
    # Unique test credentials (assuming the service has a user with these credentials)
    username = "testuser"
    password = "testpass"

    # 1. Log in
    login_resp = session.post(
        f"{BASE_URL}/login",
        json={"username": username, "password": password},
        timeout=TIMEOUT,
    )
    assert 200 <= login_resp.status_code < 300, f"Login failed: {login_resp.status_code}"
    # The session cookie should now be set in the session object

    # 2. Verify session['user_id'] after login
    session_resp = session.get(f"{BASE_URL}/session", timeout=TIMEOUT)
    assert 200 <= session_resp.status_code < 300, f"Session fetch failed: {session_resp.status_code}"
    session_data = session_resp.json()
    assert "user_id" in session_data, "session['user_id'] missing after login"
    user_id = session_data["user_id"]

    # 3. Make another request and verify session['user_id'] persists
    second_resp = session.get(f"{BASE_URL}/session", timeout=TIMEOUT)
    assert 200 <= second_resp.status_code < 300, f"Second session fetch failed: {second_resp.status_code}"
    second_data = second_resp.json()
    assert "user_id" in second_data, "session['user_id'] missing on subsequent request"
    assert second_data["user_id"] == user_id, "session['user_id'] changed across requests"

    # 4. Log out
    logout_resp = session.post(f"{BASE_URL}/logout", timeout=TIMEOUT)
    assert 200 <= logout_resp.status_code < 300, f"Logout failed: {logout_resp.status_code}"

    # 5. Verify session['user_id'] is no longer populated after logout
    post_logout_resp = session.get(f"{BASE_URL}/session", timeout=TIMEOUT)
    # After logout, the endpoint may return 401/403 or a 200 with no user_id.
    if 200 <= post_logout_resp.status_code < 300:
        post_logout_data = post_logout_resp.json()
        assert "user_id" not in post_logout_data, "session['user_id'] still present after logout"
    else:
        # Non-2xx status codes are acceptable as they indicate no authenticated session
        assert post_logout_resp.status_code >= 400, f"Unexpected status after logout: {post_logout_resp.status_code}"
        # No further checks needed for non-2xx responses
    # End of test
