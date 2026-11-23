import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
LOGIN_ENDPOINT = f"{BASE_URL}/api/v1/login/access-token"
ME_ENDPOINT = f"{BASE_URL}/api/v1/users/me"

@pytest.mark.timeout(30)
def test_superuser_me_profile():
    """
    Authenticate as the configured superuser and verify the 'me' profile.
    """
    # Step 1: Obtain access token
    login_payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    login_response = requests.post(
        LOGIN_ENDPOINT,
        data=login_payload,
        timeout=20,
    )
    assert login_response.status_code == 200, f"Login failed: {login_response.status_code} {login_response.text}"
    login_json = login_response.json()
    assert "access_token" in login_json, "Login response missing access_token"
    token = login_json["access_token"]

    # Step 2: Retrieve current user profile
    headers = {"Authorization": f"Bearer {token}"}
    me_response = requests.get(
        ME_ENDPOINT,
        headers=headers,
        timeout=20,
    )
    assert me_response.status_code == 200, f"Me endpoint failed: {me_response.status_code} {me_response.text}"
    me_json = me_response.json()
    assert me_json, "Me response body is empty"

    # Assertions for required fields
    assert me_json.get("is_active") is True, "User is not active"
    assert me_json.get("is_superuser") is True, "User is not a superuser"
    assert me_json.get("email") == "admin@example.com", "Email does not match configured superuser"
