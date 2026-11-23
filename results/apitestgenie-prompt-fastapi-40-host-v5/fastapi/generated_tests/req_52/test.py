import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
EMAIL = "test52@example.com"
OLD_PASSWORD = "oldpass123"
NEW_PASSWORD = "newpass123"
SHORT_CURRENT_PASSWORD = "1234567"  # 7 characters, below minLength 8

def test_password_update_validation_error():
    # 1. Register the user (ignore 422 if user already exists)
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": EMAIL, "password": OLD_PASSWORD},
        timeout=20,
    )
    if signup_resp.status_code not in (200, 422):
        signup_resp.raise_for_status()

    # 2. Log in to obtain access token
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": EMAIL, "password": OLD_PASSWORD},
        timeout=20,
    )
    login_resp.raise_for_status()
    token = login_resp.json()["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    # 3. Attempt to update password with too short current_password
    update_resp = requests.patch(
        f"{BASE_URL}/api/v1/users/me/password",
        json={
            "current_password": SHORT_CURRENT_PASSWORD,
            "new_password": NEW_PASSWORD,
        },
        headers=auth_headers,
        timeout=20,
    )
    assert update_resp.status_code == 422, (
        f"Expected 422, got {update_resp.status_code}. "
        f"Response: {update_resp.text}"
    )
    # Optional: check that the error message mentions minLength
    assert "detail" in update_resp.json()

    # 4. Clean up: delete the user
    delete_resp = requests.delete(
        f"{BASE_URL}/api/v1/users/me",
        headers=auth_headers,
        timeout=20,
    )
    # Deletion may fail if user was already removed; ignore errors
    if delete_resp.status_code not in (200, 404):
        delete_resp.raise_for_status()
