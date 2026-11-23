import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def get_token(email: str, password: str) -> str:
    """Authenticate and return an access token."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "grant_type": "password",
        "username": email,
        "password": password,
    }
    resp = requests.post(url, data=data, timeout=20)
    resp.raise_for_status()
    return resp.json()["access_token"]

def update_password(token: str, current_password: str, new_password: str) -> dict:
    """Update the authenticated user's password."""
    url = f"{BASE_URL}/api/v1/users/me/password"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"current_password": current_password, "new_password": new_password}
    resp = requests.patch(url, json=payload, headers=headers, timeout=20)
    resp.raise_for_status()
    return resp.json()

def test_superuser_password_update_and_revert():
    original_email = "admin@example.com"
    original_password = "password123"

    # 1. Authenticate with original credentials
    token = get_token(original_email, original_password)

    # 2. Generate a new password
    new_password = f"newpass_{uuid.uuid4().hex[:8]}"

    # 3. Update password to the new value
    resp = update_password(token, original_password, new_password)
    assert resp["message"] == "Password updated successfully"

    # 4. Verify login with the new password
    new_token = get_token(original_email, new_password)
    assert new_token is not None

    # 5. Revert password back to the original
    resp_revert = update_password(new_token, new_password, original_password)
    assert resp_revert["message"] == "Password updated successfully"

    # 6. Verify login with the original password again
    final_token = get_token(original_email, original_password)
    assert final_token is not None
