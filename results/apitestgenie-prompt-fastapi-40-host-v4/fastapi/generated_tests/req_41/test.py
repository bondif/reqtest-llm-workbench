import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_user_registration_and_deletion():
    # 1. Register a new user with random credentials
    random_email = f"{uuid.uuid4().hex[:8]}@example.com"
    random_password = "TestPass123!"
    signup_payload = {
        "email": random_email,
        "password": random_password,
        "full_name": "Test User"
    }
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=signup_payload,
        timeout=20
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    user_data = signup_resp.json()
    user_id = user_data["id"]

    # 2. Authenticate as superuser to obtain access token
    superuser_credentials = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
        "scope": ""
    }
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=superuser_credentials,
        timeout=20
    )
    assert token_resp.status_code == 200, f"Superuser login failed: {token_resp.text}"
    access_token = token_resp.json()["access_token"]
    auth_headers = {"Authorization": f"Bearer {access_token}"}

    # 3. Delete the newly created user
    delete_resp = requests.delete(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers=auth_headers,
        timeout=20
    )
    assert delete_resp.status_code == 200, f"Delete failed: {delete_resp.text}"
    delete_body = delete_resp.json()
    assert delete_body.get("message") == "User deleted successfully", (
        f"Unexpected delete message: {delete_body}"
    )

    # 4. Verify the user is actually deleted by attempting to log in
    login_payload = {
        "grant_type": "password",
        "username": random_email,
        "password": random_password,
        "scope": ""
    }
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload,
        timeout=20
    )
    assert login_resp.status_code == 400, (
        f"Login should have failed for deleted user, got {login_resp.status_code}"
    )
