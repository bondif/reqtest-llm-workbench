import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def random_email():
    return f"{uuid.uuid4().hex[:8]}@example.com"

def random_password():
    return uuid.uuid4().hex[:12]

@pytest.mark.integration
def test_user_signup_login_delete_and_fail_login():
    # 1. Register a new user
    signup_payload = {
        "email": random_email(),
        "password": random_password(),
        "full_name": "Test User"
    }
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=signup_payload,
        timeout=20
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    user_data = signup_resp.json()
    assert "id" in user_data, "Signup response missing user id"

    # 2. Authenticate to get access token
    login_payload = {
        "grant_type": "password",
        "username": signup_payload["email"],
        "password": signup_payload["password"],
        "scope": "",
        "client_id": None,
        "client_secret": None
    }
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload,
        timeout=20
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    token_data = login_resp.json()
    access_token = token_data.get("access_token")
    assert access_token, "No access token received"

    # 3. Delete the authenticated user
    delete_resp = requests.delete(
        f"{BASE_URL}/api/v1/users/me",
        headers={"Authorization": f"Bearer {access_token}"},
        timeout=20
    )
    assert delete_resp.status_code == 200, f"Delete failed: {delete_resp.text}"
    delete_msg = delete_resp.json()
    assert delete_msg.get("message") == "User deleted successfully", \
        f"Unexpected delete message: {delete_msg}"

    # 4. Verify login with deleted credentials fails
    login_again_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload,
        timeout=20
    )
    # Expecting non‑200 status (e.g., 401 Unauthorized or 400 Bad Request)
    assert login_again_resp.status_code != 200, \
        f"Login succeeded after deletion: {login_again_resp.text}"
