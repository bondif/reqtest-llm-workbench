import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
EMAIL = "test52@example.com"
PASSWORD = "oldpass123"
CURRENT_PASSWORD = "1234567"  # 7 characters, below the required 8
NEW_PASSWORD = "newpass123"

def test_password_update_validation_error():
    """
    Test that updating the password with a too‑short current_password
    results in a 422 validation error.
    """
    # 1. Register the user (ignore 422 if user already exists)
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": EMAIL, "password": PASSWORD},
        timeout=20,
    )
    assert signup_resp.status_code in (200, 422), f"Signup failed: {signup_resp.text}"

    # 2. Log in to obtain the access token
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "grant_type": "password",
            "username": EMAIL,
            "password": PASSWORD,
        },
        timeout=20,
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    token = login_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 3. Attempt to update the password with an invalid current_password
    update_resp = requests.patch(
        f"{BASE_URL}/api/v1/users/me/password",
        json={
            "current_password": CURRENT_PASSWORD,
            "new_password": NEW_PASSWORD,
        },
        headers=headers,
        timeout=20,
    )

    # 4. Verify that the response status is 422 (validation error)
    assert update_resp.status_code == 422, (
        f"Expected 422, got {update_resp.status_code}: {update_resp.text}"
    )
    # Optional: check that the response contains validation details
    assert "detail" in update_resp.json(), "Response missing validation details"
