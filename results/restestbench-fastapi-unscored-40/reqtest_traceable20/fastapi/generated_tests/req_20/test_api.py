import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
LOGIN_URL = f"{BASE_URL}/api/v1/login/access-token"
ME_URL = f"{BASE_URL}/api/v1/users/me"

TIMEOUT = 20  # seconds per request


def get_access_token(username: str, password: str) -> str:
    """
    Obtain an OAuth2 access token for the given credentials.
    """
    payload = {
        "grant_type": "password",
        "username": username,
        "password": password,
        # The OpenAPI schema allows optional fields; we omit them.
    }
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    response = requests.post(
        LOGIN_URL, data=payload, headers=headers, timeout=TIMEOUT
    )
    # Expect a 200 OK with a JSON body containing an access_token.
    assert response.status_code == 200, f"Login failed: {response.status_code} {response.text}"
    json_resp = response.json()
    assert "access_token" in json_resp, "Token not found in login response"
    return json_resp["access_token"]


def get_current_user(access_token: str) -> dict:
    """
    Retrieve the current authenticated user's profile.
    """
    headers = {"Authorization": f"Bearer {access_token}"}
    response = requests.get(ME_URL, headers=headers, timeout=TIMEOUT)
    # Expect a 200 OK with a JSON body.
    assert response.status_code == 200, f"Fetching user profile failed: {response.status_code} {response.text}"
    json_resp = response.json()
    assert json_resp, "Response body is empty"
    return json_resp


def test_superuser_profile():
    """
    Test that a superuser can authenticate and retrieve their profile correctly.
    """
    username = "admin@example.com"
    password = "password123"

    # Step 1: Authenticate and obtain token
    token = get_access_token(username, password)

    # Step 2: Retrieve the current user's profile
    user_profile = get_current_user(token)

    # Assertions for the required behavior
    assert user_profile.get("is_active") is True, "User is not active"
    assert user_profile.get("is_superuser") is True, "User is not a superuser"
    assert user_profile.get("email") == username, f"Email mismatch: expected {username}, got {user_profile.get('email')}"
    # The response body is already asserted to be non-empty in get_current_user
    # No additional assertions are made beyond the documented requirements.
