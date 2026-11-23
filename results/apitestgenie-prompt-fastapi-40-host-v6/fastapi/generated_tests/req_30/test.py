import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
LOGIN_ENDPOINT = f"{BASE_URL}/api/v1/login/access-token"
UPDATE_PASSWORD_ENDPOINT = f"{BASE_URL}/api/v1/users/me/password"

SUPERUSER_EMAIL = "admin@example.com"
ORIGINAL_PASSWORD = "password123"
NEW_PASSWORD = "TempPass123!"  # Meets minLength 8 and maxLength 40

def get_token(email: str, password: str) -> str:
    """Authenticate and return the access token."""
    payload = {
        "username": email,
        "password": password,
        "grant_type": "password",
        "scope": "",
    }
    response = requests.post(LOGIN_ENDPOINT, data=payload, timeout=20)
    assert response.status_code == 200, f"Login failed: {response.text}"
    token = response.json().get("access_token")
    assert token, "No access_token in response"
    return token

def update_password(token: str, current_password: str, new_password: str) -> requests.Response:
    """Update the authenticated user's password."""
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    payload = {
        "current_password": current_password,
        "new_password": new_password,
    }
    return requests.patch(UPDATE_PASSWORD_ENDPOINT, json=payload, headers=headers, timeout=20)

@pytest.mark.timeout(60)
def test_superuser_password_update_and_revert():
    # Step 1: Authenticate with original credentials
    token = get_token(SUPERUSER_EMAIL, ORIGINAL_PASSWORD)

    # Step 2: Update password to NEW_PASSWORD
    resp_update = update_password(token, ORIGINAL_PASSWORD, NEW_PASSWORD)
    assert resp_update.status_code == 200, f"Password update failed: {resp_update.text}"
    assert resp_update.json().get("message") == "Password updated successfully", \
        f"Unexpected message: {resp_update.json()}"

    # Step 3: Verify login with NEW_PASSWORD
    new_token = get_token(SUPERUSER_EMAIL, NEW_PASSWORD)

    # Step 4: Revert password back to ORIGINAL_PASSWORD
    resp_revert = update_password(new_token, NEW_PASSWORD, ORIGINAL_PASSWORD)
    assert resp_revert.status_code == 200, f"Password revert failed: {resp_revert.text}"
    assert resp_revert.json().get("message") == "Password updated successfully", \
        f"Unexpected revert message: {resp_revert.json()}"

    # Step 5: Verify login with ORIGINAL_PASSWORD again
    final_token = get_token(SUPERUSER_EMAIL, ORIGINAL_PASSWORD)
    assert final_token, "Failed to obtain token after reverting password"
