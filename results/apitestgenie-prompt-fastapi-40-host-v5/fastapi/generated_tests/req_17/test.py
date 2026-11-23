import uuid
import re
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

# Helper to create a user via signup
def create_user(email: str, password: str, full_name: str = "Test User"):
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {"email": email, "password": password, "full_name": full_name}
    resp = requests.post(url, json=payload, timeout=20)
    resp.raise_for_status()
    return resp.json()  # returns UserPublic

# Helper to get OAuth2 token
def get_token(username: str, password: str):
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "grant_type": "password",
        "username": username,
        "password": password,
    }
    resp = requests.post(url, data=data, timeout=20)
    resp.raise_for_status()
    return resp.json()["access_token"]

# Helper to fetch recovery HTML and extract token
def get_reset_token(email: str, token: str):
    url = f"{BASE_URL}/api/v1/password-recovery-html-content/{email}"
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.post(url, headers=headers, timeout=20)
    resp.raise_for_status()
    html = resp.text
    # Assume token appears in a URL like /reset-password?token=XYZ
    match = re.search(r"token=([A-Za-z0-9_-]+)", html)
    if not match:
        raise ValueError("Reset token not found in HTML")
    return match.group(1)

# Helper to reset password
def reset_password(reset_token: str, new_password: str):
    url = f"{BASE_URL}/api/v1/reset-password/"
    payload = {"token": reset_token, "new_password": new_password}
    resp = requests.post(url, json=payload, timeout=20)
    resp.raise_for_status()
    return resp.json()

@pytest.fixture(scope="module")
def user_credentials():
    # Generate unique email and passwords
    unique_id = uuid.uuid4().hex[:8]
    email = f"user_{unique_id}@example.com"
    initial_password = "InitialPass123"
    new_password = "NewPass456"
    # Create user
    create_user(email, initial_password)
    return {
        "email": email,
        "initial_password": initial_password,
        "new_password": new_password,
    }

def test_password_recovery_flow(user_credentials):
    email = user_credentials["email"]
    initial_password = user_credentials["initial_password"]
    new_password = user_credentials["new_password"]

    # 1. Authenticate as superuser
    superuser_token = get_token("admin@example.com", "password123")

    # 2. Request password-recovery HTML content
    reset_token = get_reset_token(email, superuser_token)

    # 3. Submit password reset request
    reset_resp = reset_password(reset_token, new_password)
    assert reset_resp == {"message": "Password updated successfully"}

    # 4. Verify login with new password
    new_token = get_token(email, new_password)
    assert new_token  # token string should be truthy
