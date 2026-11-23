import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_password_update_validation_error():
    """
    Test that updating the password with a new password shorter than the required
    minimum length (8 characters) results in a 422 Validation Error.
    """
    # 1. Register the user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": "test50@example.com",
        "password": "oldpass123"
    }
    r = requests.post(signup_url, json=signup_payload, timeout=20)
    # If the user already exists, the API may return 422; ignore that case for this test.
    assert r.status_code in (200, 422), f"Signup failed: {r.status_code} {r.text}"

    # 2. Log in to obtain an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "grant_type": "password",
        "username": "test50@example.com",
        "password": "oldpass123"
    }
    r = requests.post(login_url, data=login_payload, timeout=20)
    assert r.status_code == 200, f"Login failed: {r.status_code} {r.text}"
    token = r.json()["access_token"]

    # 3. Attempt to update the password with a too‑short new password
    update_url = f"{BASE_URL}/api/v1/users/me/password"
    update_payload = {
        "current_password": "oldpass123",
        "new_password": "1234567"  # 7 characters, below the minLength of 8
    }
    headers = {"Authorization": f"Bearer {token}"}
    r = requests.patch(update_url, json=update_payload, headers=headers, timeout=20)

    # 4. Verify that the response status code is 422 (validation error)
    assert r.status_code == 422, f"Expected 422, got {r.status_code} {r.text}"
