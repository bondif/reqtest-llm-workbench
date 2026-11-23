import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds per request


def test_update_password_validation_error():
    """
    Test that updating the password with a new password longer than the allowed maximum
    results in a 422 Unprocessable Entity response.
    """
    # 1. Register a new user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {"email": "test51@example.com", "password": "oldpass123"}
    signup_resp = requests.post(signup_url, json=signup_payload, timeout=TIMEOUT)
    assert signup_resp.status_code == 200, (
        f"Signup failed with status {signup_resp.status_code}: {signup_resp.text}"
    )

    # 2. Log in to obtain an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {"username": "test51@example.com", "password": "oldpass123"}
    login_resp = requests.post(login_url, data=login_data, timeout=TIMEOUT)
    assert login_resp.status_code == 200, (
        f"Login failed with status {login_resp.status_code}: {login_resp.text}"
    )
    token_json = login_resp.json()
    access_token = token_json.get("access_token")
    assert access_token, "Login response did not contain an access token"

    # 3. Attempt to update the password with a 129-character string
    update_url = f"{BASE_URL}/api/v1/users/me/password"
    headers = {"Authorization": f"Bearer {access_token}", "Content-Type": "application/json"}
    new_password = "a" * 129  # exactly 129 characters
    update_payload = {"current_password": "oldpass123", "new_password": new_password}
    update_resp = requests.patch(update_url, json=update_payload, headers=headers, timeout=TIMEOUT)

    # 4. Verify that the response status is 422 (validation error)
    assert update_resp.status_code == 422, (
        f"Expected status 422 for too-long password, got {update_resp.status_code}: {update_resp.text}"
    )

    # Optional: verify that the response contains validation details
    # (this is not strictly required by the requirement but helps ensure the error is due to validation)
    try:
        error_json = update_resp.json()
        assert "detail" in error_json, "Response JSON does not contain 'detail' key"
    except ValueError:
        pytest.fail("Response body is not valid JSON")
