import uuid

import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
SUPERUSER_EMAIL = "admin@example.com"
ORIGINAL_PASSWORD = "password123"
TIMEOUT = 20  # seconds


def login(email: str, password: str) -> str:
    """
    Authenticate a user and return the access token.
    """
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "grant_type": "password",
        "username": email,
        "password": password,
        "scope": "",
    }
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    response = requests.post(url, data=data, headers=headers, timeout=TIMEOUT)

    assert response.status_code == 200, (
        f"Login failed with status {response.status_code}: {response.text}"
    )
    json_resp = response.json()
    assert "access_token" in json_resp, f"Login response missing access_token: {json_resp}"
    assert "token_type" in json_resp, f"Login response missing token_type: {json_resp}"
    assert json_resp["token_type"] == "bearer", f"Unexpected token_type: {json_resp['token_type']}"

    token = json_resp["access_token"]
    assert isinstance(token, str) and token, f"Invalid access_token: {token}"
    return token


def update_password(token: str, current_password: str, new_password: str) -> dict:
    """
    Update the authenticated user's password.
    """
    url = f"{BASE_URL}/api/v1/users/me/password"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    payload = {"current_password": current_password, "new_password": new_password}
    response = requests.patch(url, json=payload, headers=headers, timeout=TIMEOUT)

    assert response.status_code == 200, (
        f"Password update failed with status {response.status_code}: {response.text}"
    )
    json_resp = response.json()
    assert "message" in json_resp, f"Password update response missing message: {json_resp}"
    assert json_resp["message"] == "Password updated successfully", (
        f"Unexpected message: {json_resp['message']}"
    )
    return json_resp


def test_superuser_password_update_and_revert():
    """
    Test that a superuser can update their password and revert it back.
    """
    # Generate a unique new password
    new_password = uuid.uuid4().hex[:12]  # 12 hex characters satisfy length constraints
    assert new_password != ORIGINAL_PASSWORD, "Generated new password should differ from original"

    # 1. Authenticate with original credentials
    token_original = login(SUPERUSER_EMAIL, ORIGINAL_PASSWORD)

    # 2. Update password to the new password
    update_password(token_original, ORIGINAL_PASSWORD, new_password)

    # 3. Authenticate with the new password
    token_new = login(SUPERUSER_EMAIL, new_password)

    # 4. Revert password back to the original
    update_password(token_new, new_password, ORIGINAL_PASSWORD)

    # 5. Authenticate again with the original password
    token_reverted = login(SUPERUSER_EMAIL, ORIGINAL_PASSWORD)

    # Verify that all tokens are valid strings
    for t in (token_original, token_new, token_reverted):
        assert isinstance(t, str) and t, f"Token is invalid: {t}"
