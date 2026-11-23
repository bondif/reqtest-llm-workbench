import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

@pytest.mark.skip(
    reason=(
        "Authentication endpoints (e.g., login, logout, session inspection) are not defined "
        "in the provided OpenAPI specification, so the required behavior cannot be "
        "tested without further documentation."
    )
)
def test_user_id_persistence():
    """
    Verify that session['user_id'] remains populated across requests until logout for
    authenticated users.

    Since the OpenAPI spec does not describe any endpoints related to authentication or
    session handling, this test is intentionally skipped. Once the relevant endpoints are
    documented, this test should be implemented to:
      1. Authenticate a user (e.g., POST /login) and capture the session cookie.
      2. Perform a subsequent request that returns the current session data
         (e.g., GET /session) and assert that 'user_id' matches the logged‑in user.
      3. Call the logout endpoint (e.g., POST /logout) and verify that subsequent
         requests no longer contain 'user_id' in the session.

    All requests should include a timeout of 20 seconds to avoid hanging.
    """
    # Placeholder for future implementation.
    pass
