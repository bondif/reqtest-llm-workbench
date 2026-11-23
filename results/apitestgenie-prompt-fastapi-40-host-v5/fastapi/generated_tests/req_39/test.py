import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def generate_random_user():
    """Generate a random email and password for testing."""
    email = f"{uuid.uuid4().hex[:8]}@example.com"
    password = "TestPass123!"
    return email, password

def test_user_registration_and_deletion():
    # 1. Register a new user
    email, password = generate_random_user()
    signup_payload = {
        "email": email,
        "password": password,
        "full_name": "Test User"
    }
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=signup_payload,
        timeout=20
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_data = signup_resp.json()
    assert "id" in signup_data, "Signup response missing user id"

    # 2. Authenticate to obtain access token
    login_payload = {
        "grant_type": "password",
        "username": email,
        "password": password,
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
    delete_data = delete_resp.json()
    assert delete_data.get("message") == "User deleted successfully", \
        f"Unexpected delete message: {delete_data.get('message')}"

    # 4. Attempt to login again with deleted credentials
    re_login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload,
        timeout=20
    )
    # Expect failure (status code not 200)
    assert re_login_resp.status_code != 200, \
        f"Re-login succeeded unexpectedly: {re_login_resp.text}"
    # Optionally check for 401 Unauthorized
    assert re_login_resp.status_code in (401, 400, 422), \
        f"Unexpected status code after deletion: {re_login_resp.status_code}"
