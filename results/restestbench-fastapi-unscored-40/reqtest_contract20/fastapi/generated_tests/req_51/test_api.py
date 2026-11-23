import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_update_password_validation_error():
    # Register a new user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": "test51@example.com",
        "password": "oldpass123"
    }
    signup_resp = requests.post(
        signup_url,
        json=signup_payload,
        timeout=20
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"

    # Login to obtain access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": "test51@example.com",
        "password": "oldpass123"
    }
    login_resp = requests.post(
        login_url,
        data=login_payload,
        timeout=20
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    token = login_resp.json().get("access_token")
    assert token, "No access token received"

    # Attempt to update password with a 129-character new password
    update_url = f"{BASE_URL}/api/v1/users/me/password"
    update_payload = {
        "current_password": "oldpass123",
        "new_password": "a" * 129
    }
    headers = {"Authorization": f"Bearer {token}"}
    update_resp = requests.patch(
        update_url,
        json=update_payload,
        headers=headers,
        timeout=20
    )
    # Verify that the service returns a validation error (422)
    assert update_resp.status_code == 422, f"Expected 422, got {update_resp.status_code}"
    # Optional: check that the response contains a validation error detail
    # (not required by the specification, but useful for debugging)
    # assert "detail" in update_resp.json() or "errors" in update_resp.json() or "message" in update_resp.json()
    # The above assertion is commented out to avoid asserting undocumented behavior.
