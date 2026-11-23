import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def random_email() -> str:
    """Generate a unique email address for testing."""
    return f"test_{uuid.uuid4().hex[:8]}@example.com"

def test_update_user_profile():
    # 1. Register a new user
    register_payload = {
        "email": random_email(),
        "password": "Password123",
        "full_name": "Test User"
    }
    reg_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=register_payload,
        timeout=20
    )
    assert reg_resp.status_code == 200, f"Signup failed: {reg_resp.text}"
    reg_data = reg_resp.json()
    assert "id" in reg_data, "Signup response missing user id"

    # 2. Obtain access token
    token_payload = {
        "grant_type": "password",
        "username": register_payload["email"],
        "password": register_payload["password"],
        "scope": "",
        "client_id": None,
        "client_secret": None
    }
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=token_payload,
        timeout=20
    )
    assert token_resp.status_code == 200, f"Token request failed: {token_resp.text}"
    token_data = token_resp.json()
    access_token = token_data.get("access_token")
    assert access_token, "No access token received"

    # 3. Update user profile
    new_email = random_email()
    update_payload = {
        "email": new_email,
        "full_name": "Updated Name"
    }
    headers = {"Authorization": f"Bearer {access_token}"}
    update_resp = requests.patch(
        f"{BASE_URL}/api/v1/users/me",
        json=update_payload,
        headers=headers,
        timeout=20
    )
    assert update_resp.status_code == 200, f"Profile update failed: {update_resp.text}"
    update_data = update_resp.json()

    # 4. Verify response body
    assert update_data.get("email") == new_email, (
        f"Email not updated correctly: expected {new_email}, got {update_data.get('email')}"
    )
    assert update_data.get("full_name") == "Updated Name", (
        f"Full name not updated correctly: expected 'Updated Name', got {update_data.get('full_name')}"
    )
