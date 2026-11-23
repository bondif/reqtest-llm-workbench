import uuid
import re
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def get_superuser_token():
    """Authenticate as superuser and return access token."""
    data = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
    }
    resp = requests.post(f"{BASE_URL}/api/v1/login/access-token", data=data, timeout=20)
    resp.raise_for_status()
    return resp.json()["access_token"]

def create_user(token, email, password):
    """Create a new user using superuser token."""
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "email": email,
        "password": password,
        "is_active": True,
        "is_superuser": False,
        "full_name": "Test User",
    }
    resp = requests.post(f"{BASE_URL}/api/v1/users/", json=payload, headers=headers, timeout=20)
    resp.raise_for_status()
    return resp.json()

def get_recovery_html(token, email):
    """Retrieve password‑recovery HTML content for the user."""
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.post(f"{BASE_URL}/api/v1/password-recovery-html-content/{email}",
                         headers=headers, timeout=20)
    resp.raise_for_status()
    return resp.text

def extract_token_from_html(html):
    """Extract the reset token from the HTML content."""
    # Assuming the token appears in a query param like ?token=XYZ
    match = re.search(r"token=([A-Za-z0-9_-]+)", html)
    if not match:
        raise ValueError("Reset token not found in HTML content")
    return match.group(1)

def reset_password(token, new_password):
    """Reset the password using the extracted token."""
    payload = {"token": token, "new_password": new_password}
    resp = requests.post(f"{BASE_URL}/api/v1/reset-password/", json=payload, timeout=20)
    resp.raise_for_status()
    return resp.json()

def login_user(email, password):
    """Login with given credentials and return the token."""
    data = {
        "grant_type": "password",
        "username": email,
        "password": password,
    }
    resp = requests.post(f"{BASE_URL}/api/v1/login/access-token", data=data, timeout=20)
    resp.raise_for_status()
    return resp.json()["access_token"]

@pytest.mark.integration
def test_password_recovery_flow():
    # 1. Superuser authentication
    super_token = get_superuser_token()

    # 2. Create a new user
    user_email = f"user_{uuid.uuid4().hex[:8]}@example.com"
    initial_password = "InitialPass123"
    create_user(super_token, user_email, initial_password)

    # 3. Request recovery HTML content
    html_content = get_recovery_html(super_token, user_email)

    # 4. Extract reset token
    reset_token = extract_token_from_html(html_content)

    # 5. Reset password
    new_password = "NewPass456"
    reset_resp = reset_password(reset_token, new_password)
    assert reset_resp == {"message": "Password updated successfully"}

    # 6. Verify login with new password
    new_token = login_user(user_email, new_password)
    assert isinstance(new_token, str) and len(new_token) > 0
