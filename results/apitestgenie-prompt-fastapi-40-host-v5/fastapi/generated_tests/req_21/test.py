import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_user_registration_and_profile():
    # 1. Register a new user with a unique email
    unique_email = f"test_{uuid.uuid4().hex[:8]}@example.com"
    password = "StrongPass123"
    signup_payload = {
        "email": unique_email,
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
    assert signup_data["email"] == unique_email

    # 2. Obtain an access token via login
    login_payload = {
        "grant_type": "password",
        "username": unique_email,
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

    # 3. Retrieve the authenticated user's profile
    headers = {"Authorization": f"Bearer {access_token}"}
    me_resp = requests.get(
        f"{BASE_URL}/api/v1/users/me",
        headers=headers,
        timeout=20
    )
    assert me_resp.status_code == 200, f"Me endpoint failed: {me_resp.text}"
    me_data = me_resp.json()
    assert me_data, "Response body is empty"

    # 4. Validate profile fields
    assert me_data.get("is_active") is True, "User is not active"
    assert me_data.get("is_superuser") is False, "User should not be superuser"
    assert me_data.get("email") == unique_email, "Email mismatch"
