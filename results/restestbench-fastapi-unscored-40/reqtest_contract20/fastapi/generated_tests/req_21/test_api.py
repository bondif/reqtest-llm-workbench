import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds per request


def test_user_registration_and_profile():
    """
    Test the user registration, login, and profile retrieval flow.

    Steps:
    1. Register a new user with a unique email and password.
    2. Obtain an access token using the login endpoint.
    3. Retrieve the authenticated user's profile using the token.
    4. Verify the profile response contains the expected fields and values.
    """
    # Generate a unique test email to avoid collisions
    test_email = f"test-{uuid.uuid4()}@example.com"
    test_password = "TestPassword123!"

    # 1. Register a new user
    signup_payload = {"email": test_email, "password": test_password}
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=signup_payload,
        timeout=TIMEOUT,
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_data = signup_resp.json()
    # Verify that the response contains the email and an id
    assert "email" in signup_data, "Signup response missing 'email'"
    assert signup_data["email"] == test_email, "Signup email mismatch"
    assert "id" in signup_data, "Signup response missing 'id'"

    # 2. Obtain an access token
    token_payload = {"username": test_email, "password": test_password}
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=token_payload,
        timeout=TIMEOUT,
    )
    assert token_resp.status_code == 200, f"Token request failed: {token_resp.text}"
    token_data = token_resp.json()
    assert "access_token" in token_data, "Token response missing 'access_token'"
    access_token = token_data["access_token"]

    # 3. Retrieve the authenticated user's profile
    headers = {"Authorization": f"Bearer {access_token}"}
    profile_resp = requests.get(
        f"{BASE_URL}/api/v1/users/me",
        headers=headers,
        timeout=TIMEOUT,
    )
    assert profile_resp.status_code == 200, f"Profile request failed: {profile_resp.text}"
    profile_data = profile_resp.json()

    # 4. Verify the profile response
    # Ensure the response body is present (non-empty)
    assert profile_data, "Profile response body is empty"

    # Verify 'is_active' is True
    assert (
        profile_data.get("is_active") is True
    ), f"Expected 'is_active' to be True, got {profile_data.get('is_active')}"

    # Verify 'is_superuser' is False
    assert (
        profile_data.get("is_superuser") is False
    ), f"Expected 'is_superuser' to be False, got {profile_data.get('is_superuser')}"

    # Verify 'email' matches the registered email
    assert (
        profile_data.get("email") == test_email
    ), f"Expected email '{test_email}', got '{profile_data.get('email')}'"
