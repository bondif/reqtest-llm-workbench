import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

def test_password_update_validation_error():
    """
    Test that updating the password with a current_password of exactly 7 characters
    results in a 422 Validation Error.
    """
    # 1. Register a new user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": "test52@example.com",
        "password": "oldpass123"
    }
    signup_resp = requests.post(
        signup_url,
        json=signup_payload,
        timeout=TIMEOUT
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.status_code} {signup_resp.text}"

    # 2. Login to obtain an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": "test52@example.com",
        "password": "oldpass123"
    }
    login_resp = requests.post(
        login_url,
        data=login_payload,
        timeout=TIMEOUT
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.status_code} {login_resp.text}"
    login_json = login_resp.json()
    assert "access_token" in login_json, "Login response missing access_token"
    token = login_json["access_token"]

    # 3. Attempt to update password with a 7-character current_password
    update_url = f"{BASE_URL}/api/v1/users/me/password"
    update_payload = {
        "current_password": "1234567",  # exactly 7 characters
        "new_password": "newpass123"
    }
    headers = {
        "Authorization": f"Bearer {token}"
    }
    update_resp = requests.patch(
        update_url,
        json=update_payload,
        headers=headers,
        timeout=TIMEOUT
    )
    # 4. Verify that the response status code is 422 (validation error)
    assert update_resp.status_code == 422, f"Expected 422, got {update_resp.status_code} {update_resp.text}"
    # Optional: verify that the response contains a validation error message
    # (not required by the specification, but useful for debugging)
    # assert "detail" in update_resp.json() or "message" in update_resp.json()
    # The test focuses only on the status code as per the requirement.
