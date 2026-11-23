import uuid
import re
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_password_recovery_flow():
    # 1. Create a new user with a generated email and initial password
    user_email = f"{uuid.uuid4()}@example.com"
    initial_password = "InitialPass123!"
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_resp = requests.post(
        signup_url,
        json={"email": user_email, "password": initial_password},
        timeout=TIMEOUT,
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_data = signup_resp.json()
    assert signup_data.get("email") == user_email, "Signup email mismatch"
    assert "id" in signup_data, "Signup response missing user id"

    # 2. Authenticate as the superuser
    superuser_login_url = f"{BASE_URL}/api/v1/login/access-token"
    superuser_resp = requests.post(
        superuser_login_url,
        data={
            "username": "admin@example.com",
            "password": "password123",
        },
        timeout=TIMEOUT,
    )
    assert superuser_resp.status_code == 200, f"Superuser login failed: {superuser_resp.text}"
    superuser_token = superuser_resp.json().get("access_token")
    assert superuser_token, "Superuser token not found in response"

    # 3. Request the password-recovery HTML content for the created user's email
    recovery_html_url = f"{BASE_URL}/api/v1/password-recovery-html-content/{requests.utils.quote(user_email)}"
    recovery_html_resp = requests.post(
        recovery_html_url,
        headers={"Authorization": f"Bearer {superuser_token}"},
        timeout=TIMEOUT,
    )
    assert recovery_html_resp.status_code == 200, f"Recovery HTML request failed: {recovery_html_resp.text}"
    html_content = recovery_html_resp.text

    # Extract the reset token from the HTML content
    # The exact format is not specified; we look for a token parameter in a URL
    token_match = re.search(r"token=([A-Za-z0-9_-]+)", html_content)
    assert token_match, "Reset token not found in recovery HTML content"
    reset_token = token_match.group(1)

    # 4. Submit the password reset request using the extracted reset token and a new password
    new_password = "NewPass456!"
    reset_url = f"{BASE_URL}/api/v1/reset-password/"
    reset_resp = requests.post(
        reset_url,
        json={"token": reset_token, "new_password": new_password},
        timeout=TIMEOUT,
    )
    assert reset_resp.status_code == 200, f"Password reset failed: {reset_resp.text}"
    reset_json = reset_resp.json()
    assert reset_json == {"message": "Password updated successfully"}, (
        f"Unexpected reset response JSON: {reset_json}"
    )

    # 5. Verify that login with the new password succeeds
    new_login_resp = requests.post(
        superuser_login_url,
        data={
            "username": user_email,
            "password": new_password,
        },
        timeout=TIMEOUT,
    )
    assert new_login_resp.status_code == 200, f"Login with new password failed: {new_login_resp.text}"
    new_login_data = new_login_resp.json()
    assert "access_token" in new_login_data, "New login response missing access token"
    assert new_login_data["access_token"], "New login token is empty"
    # Optional: ensure the new token is different from the superuser token
    assert new_login_data["access_token"] != superuser_token, "New token should differ from superuser token"
