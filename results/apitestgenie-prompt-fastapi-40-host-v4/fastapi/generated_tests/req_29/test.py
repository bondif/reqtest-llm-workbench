import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_update_user_profile():
    # Generate unique emails for registration and update
    reg_email = f"{uuid.uuid4().hex}@example.com"
    new_email = f"{uuid.uuid4().hex}@example.com"
    password = "Password123"
    initial_full_name = "Test User"

    # 1. Register a new user
    signup_payload = {
        "email": reg_email,
        "password": password,
        "full_name": initial_full_name
    }
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=signup_payload,
        timeout=20
    )
    assert resp.status_code == 200, f"Signup failed: {resp.text}"
    user_data = resp.json()
    assert "id" in user_data, "User ID missing in signup response"

    # 2. Obtain an access token for the new user
    token_payload = {
        "username": reg_email,
        "password": password,
        "grant_type": "password",
        "scope": ""
    }
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=token_payload,
        timeout=20
    )
    assert resp.status_code == 200, f"Token request failed: {resp.text}"
    token_data = resp.json()
    access_token = token_data.get("access_token")
    assert access_token, "No access token received"

    headers = {"Authorization": f"Bearer {access_token}"}

    # 3. Update the authenticated user's profile
    update_payload = {
        "email": new_email,
        "full_name": "Updated Name"
    }
    resp = requests.patch(
        f"{BASE_URL}/api/v1/users/me",
        json=update_payload,
        headers=headers,
        timeout=20
    )
    assert resp.status_code == 200, f"Profile update failed: {resp.text}"
    updated_user = resp.json()
    assert updated_user.get("email") == new_email, (
        f"Email not updated correctly: expected {new_email}, got {updated_user.get('email')}"
    )
    assert updated_user.get("full_name") == "Updated Name", (
        f"Full name not updated correctly: expected 'Updated Name', got {updated_user.get('full_name')}"
    )
