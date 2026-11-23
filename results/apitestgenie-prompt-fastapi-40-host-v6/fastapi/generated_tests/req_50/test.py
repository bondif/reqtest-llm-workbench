import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_password_update_validation_error():
    # 1. Register a new user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": "test50@example.com",
        "password": "oldpass123"
    }
    signup_resp = requests.post(signup_url, json=signup_payload, timeout=20)
    # If the user already exists, the API may return 422; we ignore that for idempotence
    assert signup_resp.status_code in (200, 422), f"Signup failed: {signup_resp.text}"

    # 2. Log in to obtain access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "grant_type": "password",
        "username": "test50@example.com",
        "password": "oldpass123"
    }
    login_resp = requests.post(login_url, data=login_payload, timeout=20)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    token = login_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 3. Attempt to update password with a too‑short new password
    update_pw_url = f"{BASE_URL}/api/v1/users/me/password"
    update_pw_payload = {
        "current_password": "oldpass123",
        "new_password": "1234567"  # 7 characters, below the required minLength of 8
    }
    update_resp = requests.patch(update_pw_url, json=update_pw_payload, headers=headers, timeout=20)

    # 4. Verify that the response status is 422 (validation error)
    assert update_resp.status_code == 422, f"Expected 422, got {update_resp.status_code}"
    # Optional: check that the error message mentions the password length
    error_detail = update_resp.json().get("detail", [])
    assert any("new_password" in err.get("loc", []) for err in error_detail), "Password length error not reported"
