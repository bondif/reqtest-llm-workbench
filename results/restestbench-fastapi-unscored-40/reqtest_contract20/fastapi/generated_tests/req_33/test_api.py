import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
LOGIN_URL = f"{BASE_URL}/api/v1/login/access-token"
UPDATE_PASSWORD_URL = f"{BASE_URL}/api/v1/users/me/password"

# Superuser credentials provided by the requirement
SUPERUSER_EMAIL = "admin@example.com"
SUPERUSER_PASSWORD = "password123"

def test_update_password_same_as_current():
    """
    Test that updating the password to the same value as the current one
    returns a 400 status code with the expected error detail.
    """
    # Step 1: Authenticate as superuser to obtain an access token
    login_payload = {
        "username": SUPERUSER_EMAIL,
        "password": SUPERUSER_PASSWORD,
    }
    login_response = requests.post(
        LOGIN_URL,
        data=login_payload,
        timeout=20,
    )
    assert login_response.status_code == 200, (
        f"Login failed with status {login_response.status_code}: {login_response.text}"
    )
    token = login_response.json().get("access_token")
    assert token, "No access token received from login response"

    # Step 2: Attempt to update own password with the same current and new password
    update_payload = {
        "current_password": SUPERUSER_PASSWORD,
        "new_password": SUPERUSER_PASSWORD,
    }
    headers = {"Authorization": f"Bearer {token}"}
    update_response = requests.patch(
        UPDATE_PASSWORD_URL,
        json=update_payload,
        headers=headers,
        timeout=20,
    )

    # Step 3: Verify the response status code and error detail
    assert update_response.status_code == 400, (
        f"Expected status 400, got {update_response.status_code}: {update_response.text}"
    )
    detail = update_response.json().get("detail")
    assert detail == "New password cannot be the same as the current one", (
        f"Unexpected error detail: {detail}"
    )
