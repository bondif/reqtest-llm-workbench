import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_password_update_validation_error():
    """
    Test that updating the password with a too‑short current_password
    results in a 422 validation error.
    """
    # 1. Register a new user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": "test52@example.com",
        "password": "oldpass123",
        "full_name": "Test User"
    }
    signup_resp = requests.post(
        signup_url,
        json=signup_payload,
        timeout=20
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"

    # 2. Log in to obtain an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "grant_type": "password",
        "username": "test52@example.com",
        "password": "oldpass123",
        "scope": "",
        "client_id": None,
        "client_secret": None
    }
    login_resp = requests.post(
        login_url,
        data=login_payload,
        timeout=20
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    token = login_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 3. Attempt to update password with a 7‑character current_password
    update_pw_url = f"{BASE_URL}/api/v1/users/me/password"
    update_pw_payload = {
        "current_password": "1234567",   # exactly 7 characters, below min length of 8
        "new_password": "newpass123"
    }
    update_pw_resp = requests.patch(
        update_pw_url,
        json=update_pw_payload,
        headers=headers,
        timeout=20
    )

    # 4. Verify that the response status is 422 (validation error)
    assert update_pw_resp.status_code == 422, (
        f"Expected 422, got {update_pw_resp.status_code}: {update_pw_resp.text}"
    )
