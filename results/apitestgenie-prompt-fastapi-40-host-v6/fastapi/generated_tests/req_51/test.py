import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_password_update_exceeds_max_length():
    """
    Test that updating the password with a string longer than the allowed maximum
    results in a 422 Validation Error.
    """
    # 1. Register a new user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": "test51@example.com",
        "password": "oldpass123",
        "full_name": "Test User"
    }
    signup_resp = requests.post(signup_url, json=signup_payload, timeout=20)
    # If the user already exists, the test should still proceed with login
    assert signup_resp.status_code in (200, 422), f"Signup failed: {signup_resp.text}"

    # 2. Log in to obtain a token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": "test51@example.com",
        "password": "oldpass123",
        "grant_type": "password"
    }
    login_resp = requests.post(login_url, data=login_payload, timeout=20)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    token = login_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 3. Attempt to update password with 129 'a' characters
    update_url = f"{BASE_URL}/api/v1/users/me/password"
    new_password = "a" * 129  # 129 characters, exceeds maxLength 40
    update_payload = {
        "current_password": "oldpass123",
        "new_password": new_password
    }
    update_resp = requests.patch(update_url, json=update_payload, headers=headers, timeout=20)

    # 4. Verify that the response status is 422
    assert update_resp.status_code == 422, (
        f"Expected 422, got {update_resp.status_code}. Response: {update_resp.text}"
    )
