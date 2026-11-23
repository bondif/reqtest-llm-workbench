import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds per request


@pytest.fixture
def session():
    """Provide a requests session with default timeout."""
    with requests.Session() as s:
        yield s


def test_user_registration_and_profile(session):
    """
    Test the user registration, login, and profile retrieval flow.

    Steps:
    1. Register a new user via /api/v1/users/signup.
    2. Obtain an access token via /api/v1/login/access-token.
    3. Retrieve the authenticated user's profile via /api/v1/users/me.
    4. Verify response body is present and contains expected fields.
    """
    # Generate unique test data
    test_email = f"testuser+{uuid.uuid4().hex}@example.com"
    test_password = "TestPassword123"
    test_full_name = "Test User"

    # 1. Register a new user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": test_email,
        "password": test_password,
        "full_name": test_full_name,
    }
    signup_resp = session.post(
        signup_url,
        json=signup_payload,
        timeout=TIMEOUT,
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_data = signup_resp.json()
    # Assert that the returned email matches the one we sent
    assert signup_data.get("email") == test_email, "Signup returned unexpected email"

    # 2. Obtain an access token
    token_url = f"{BASE_URL}/api/v1/login/access-token"
    token_payload = {
        "grant_type": "password",
        "username": test_email,
        "password": test_password,
    }
    token_resp = session.post(
        token_url,
        data=token_payload,
        timeout=TIMEOUT,
    )
    assert token_resp.status_code == 200, f"Token request failed: {token_resp.text}"
    token_data = token_resp.json()
    access_token = token_data.get("access_token")
    token_type = token_data.get("token_type", "bearer")
    assert access_token, "No access token received"
    assert token_type.lower() == "bearer", f"Unexpected token type: {token_type}"

    # 3. Retrieve the authenticated user's profile
    profile_url = f"{BASE_URL}/api/v1/users/me"
    headers = {"Authorization": f"Bearer {access_token}"}
    profile_resp = session.get(
        profile_url,
        headers=headers,
        timeout=TIMEOUT,
    )
    assert profile_resp.status_code == 200, f"Profile request failed: {profile_resp.text}"
    profile_data = profile_resp.json()

    # 4. Verify response body is present (non-empty)
    assert profile_data, "Profile response body is empty"

    # Verify specific fields
    assert profile_data.get("email") == test_email, "Profile email does not match"
    assert profile_data.get("is_active") is True, "Profile is_active is not True"
    assert profile_data.get("is_superuser") is False, "Profile is_superuser is not False"

    # Additional sanity checks (not explicitly required but useful)
    assert "id" in profile_data, "Profile missing 'id' field"
    assert isinstance(profile_data.get("id"), str), "'id' field is not a string"
    # The 'full_name' field may be None or a string; no assertion on its value

    # Note: The test assumes that the email address is unique for each run.
    # If the service does not enforce uniqueness, duplicate registrations may
    # cause the signup step to fail with a 422 status code. In such a case,
    # the test will fail at the signup assertion.
