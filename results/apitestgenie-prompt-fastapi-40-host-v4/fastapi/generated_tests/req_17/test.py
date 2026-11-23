import uuid
import re
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def get_superuser_token():
    """Authenticate as superuser and return the bearer token."""
    data = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
    }
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=data,
        timeout=20,
    )
    assert resp.status_code == 200, f"Superuser login failed: {resp.text}"
    token = resp.json()["access_token"]
    return token

def extract_token_from_html(html: str) -> str:
    """
    Extract the reset token from the HTML content.
    Assumes the token appears as a query parameter `token=...` in a link.
    """
    match = re.search(r"token=([A-Za-z0-9_-]+)", html)
    assert match, "Reset token not found in HTML content"
    return match.group(1)

@pytest.mark.timeout(30)
def test_password_recovery_and_reset():
    # 1. Create a new user
    user_email = f"{uuid.uuid4().hex[:8]}@example.com"
    initial_password = "InitialPass123"
    signup_payload = {
        "email": user_email,
        "password": initial_password,
        "full_name": "Test User",
    }
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=signup_payload,
        timeout=20,
    )
    assert resp.status_code == 200, f"Signup failed: {resp.text}"
    created_user = resp.json()
    assert created_user["email"] == user_email

    # 2. Get superuser token
    super_token = get_superuser_token()
    headers = {"Authorization": f"Bearer {super_token}"}

    # 3. Request password‑recovery HTML content
    resp = requests.post(
        f"{BASE_URL}/api/v1/password-recovery-html-content/{user_email}",
        headers=headers,
        timeout=20,
    )
    assert resp.status_code == 200, f"Password recovery HTML request failed: {resp.text}"
    html_content = resp.text
    assert isinstance(html_content, str) and len(html_content) > 0

    # 4. Extract reset token
    reset_token = extract_token_from_html(html_content)

    # 5. Reset password
    new_password = "NewPass456"
    reset_payload = {
        "token": reset_token,
        "new_password": new_password,
    }
    resp = requests.post(
        f"{BASE_URL}/api/v1/reset-password/",
        json=reset_payload,
        timeout=20,
    )
    assert resp.status_code == 200, f"Password reset failed: {resp.text}"
    assert resp.json() == {"message": "Password updated successfully"}, "Unexpected reset response"

    # 6. Verify login with new password
    login_payload = {
        "grant_type": "password",
        "username": user_email,
        "password": new_password,
    }
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload,
        timeout=20,
    )
    assert resp.status_code == 200, f"Login with new password failed: {resp.text}"
    assert "access_token" in resp.json(), "No access token returned after password reset"
