import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

@pytest.mark.timeout(TIMEOUT)
def test_update_password_validation_error():
    """
    Test that attempting to update the password with a new password of exactly 7 characters
    results in a 422 Validation Error response.
    """
    # 1. Register a new user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": "test50@example.com",
        "password": "oldpass123"
    }
    signup_resp = requests.post(
        signup_url,
        json=signup_payload,
        timeout=TIMEOUT
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"

    # 2. Log in to obtain an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": "test50@example.com",
        "password": "oldpass123"
    }
    login_resp = requests.post(
        login_url,
        data=login_payload,
        timeout=TIMEOUT
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    access_token = login_resp.json().get("access_token")
    assert access_token, "No access token received"

    # 3. Attempt to update the password with a 7-character new password
    patch_url = f"{BASE_URL}/api/v1/users/me/password"
    patch_payload = {
        "current_password": "oldpass123",
        "new_password": "1234567"  # exactly 7 characters
    }
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    patch_resp = requests.patch(
        patch_url,
        json=patch_payload,
        headers=headers,
        timeout=TIMEOUT
    )

    # 4. Verify that the response status code is 422 (Validation Error)
    assert patch_resp.status_code == 422, f"Expected 422, got {patch_resp.status_code}"
    # Optional: check that the response contains a validation error message
    # (not required by the specification, but useful for debugging)
    # assert "detail" in patch_resp.json(), "No validation error detail in response"
