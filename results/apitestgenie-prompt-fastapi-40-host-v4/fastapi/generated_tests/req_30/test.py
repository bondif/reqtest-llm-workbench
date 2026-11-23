import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
LOGIN_URL = f"{BASE_URL}/api/v1/login/access-token"
UPDATE_PWD_URL = f"{BASE_URL}/api/v1/users/me/password"

SUPERUSER_EMAIL = "admin@example.com"
ORIGINAL_PASSWORD = "password123"

def get_token(email: str, password: str) -> str:
    """Helper to obtain an access token for given credentials."""
    data = {
        "username": email,
        "password": password,
        "grant_type": "password",
    }
    resp = requests.post(LOGIN_URL, data=data, timeout=20)
    resp.raise_for_status()
    return resp.json()["access_token"]

def update_password(token: str, current_pwd: str, new_pwd: str) -> str:
    """Helper to update password; returns the message from the response."""
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"current_password": current_pwd, "new_password": new_pwd}
    resp = requests.patch(UPDATE_PWD_URL, json=payload, headers=headers, timeout=20)
    resp.raise_for_status()
    return resp.json()["message"]

@pytest.mark.timeout(60)
def test_superuser_password_update_and_revert():
    # 1. Log in with original credentials
    token = get_token(SUPERUSER_EMAIL, ORIGINAL_PASSWORD)

    # 2. Generate a new random password
    new_password = f"NewPass!{uuid.uuid4().hex[:8]}"

    # 3. Update password to the new one
    msg = update_password(token, ORIGINAL_PASSWORD, new_password)
    assert msg == "Password updated successfully", f"Unexpected message: {msg}"

    # 4. Verify login with the new password
    new_token = get_token(SUPERUSER_EMAIL, new_password)
    assert new_token, "Failed to obtain token with new password"

    # 5. Revert password back to original
    revert_msg = update_password(new_token, new_password, ORIGINAL_PASSWORD)
    assert revert_msg == "Password updated successfully", f"Unexpected revert message: {revert_msg}"

    # 6. Verify login with the original password again
    final_token = get_token(SUPERUSER_EMAIL, ORIGINAL_PASSWORD)
    assert final_token, "Failed to obtain token with original password after revert"
