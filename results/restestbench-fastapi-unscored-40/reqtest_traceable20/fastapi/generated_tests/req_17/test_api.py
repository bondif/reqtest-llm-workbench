import uuid
import re
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def get_access_token(username: str, password: str) -> str:
    """Obtain OAuth2 access token for given credentials."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "grant_type": "password",
        "username": username,
        "password": password,
    }
    resp = requests.post(url, data=data, timeout=20)
    assert resp.status_code == 200, f"Token request failed: {resp.status_code} {resp.text}"
    token = resp.json().get("access_token")
    assert token, "No access_token in response"
    return token

def create_user(token: str, email: str, password: str) -> dict:
    """Create a new user via the API."""
    url = f"{BASE_URL}/api/v1/users/"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "email": email,
        "password": password,
        "is_active": True,
        "is_superuser": False,
        "full_name": "Test User",
    }
    resp = requests.post(url, json=payload, headers=headers, timeout=20)
    assert resp.status_code == 200, f"User creation failed: {resp.status_code} {resp.text}"
    return resp.json()

def get_password_recovery_html(token: str, email: str) -> str:
    """Retrieve the password recovery HTML content for a user."""
    url = f"{BASE_URL}/api/v1/password-recovery-html-content/{email}"
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.post(url, headers=headers, timeout=20)
    assert resp.status_code == 200, f"Password recovery HTML request failed: {resp.status_code} {resp.text}"
    assert resp.headers.get("Content-Type", "").startswith("text/html"), "Expected HTML content type"
    return resp.text

def reset_password(token: str, new_password: str) -> dict:
    """Reset password using the provided token."""
    url = f"{BASE_URL}/api/v1/reset-password/"
    payload = {"token": token, "new_password": new_password}
    resp = requests.post(url, json=payload, timeout=20)
    assert resp.status_code == 200, f"Password reset failed: {resp.status_code} {resp.text}"
    return resp.json()

@pytest.mark.timeout(120)
def test_password_recovery_and_reset_flow():
    # 1. Authenticate as superuser
    superuser_token = get_access_token("admin@example.com", "password123")

    # 2. Create a new user with unique email
    unique_email = f"testuser_{uuid.uuid4().hex[:8]}@example.com"
    initial_password = "InitialPass123"
    user = create_user(superuser_token, unique_email, initial_password)
    assert user["email"] == unique_email, "Created user email mismatch"

    # 3. Request password-recovery HTML content
    html_content = get_password_recovery_html(superuser_token, unique_email)
    assert html_content, "Empty HTML content received"

    # 4. Extract reset token from HTML
    # The exact format of the token in the HTML is not documented.
    # We attempt to find a token parameter in a URL or a hidden input.
    token_match = re.search(r'token=([A-Za-z0-9_-]+)', html_content)
    if not token_match:
        # Try to find a UUID pattern
        token_match = re.search(r'([0-9a-fA-F-]{36})', html_content)
    assert token_match, "Reset token not found in HTML content"
    reset_token = token_match.group(1)

    # 5. Submit password reset request
    new_password = "NewSecurePass456"
    reset_response = reset_password(reset_token, new_password)
    assert reset_response == {"message": "Password updated successfully"}, \
        f"Unexpected reset response: {reset_response}"

    # 6. Verify login with new password succeeds
    new_token = get_access_token(unique_email, new_password)
    assert new_token, "Failed to obtain token with new password"

    # All assertions passed; test succeeds
    assert True
