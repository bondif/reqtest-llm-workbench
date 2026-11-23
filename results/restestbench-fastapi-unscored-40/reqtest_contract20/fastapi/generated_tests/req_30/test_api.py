import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
LOGIN_URL = f"{BASE_URL}/api/v1/login/access-token"
UPDATE_PASSWORD_URL = f"{BASE_URL}/api/v1/users/me/password"

SUPERUSER_EMAIL = "admin@example.com"
SUPERUSER_PASSWORD = "password123"

# Generate a unique new password for the test
NEW_PASSWORD = f"newpass-{uuid.uuid4().hex[:8]}"


def get_access_token(email: str, password: str) -> str:
    """
    Obtain an OAuth2 access token using the password grant.
    """
    data = {
        "username": email,
        "password": password,
        # grant_type, scope, client_id, client_secret are optional per spec
    }
    response = requests.post(LOGIN_URL, data=data, timeout=20)
    assert response.status_code == 200, f"Login failed: {response.status_code} {response.text}"
    json_resp = response.json()
    assert "access_token" in json_resp, "Response missing access_token"
    return json_resp["access_token"]


def update_password(token: str, current_password: str, new_password: str) -> requests.Response:
    """
    Update the authenticated user's password.
    """
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"current_password": current_password, "new_password": new_password}
    response = requests.patch(UPDATE_PASSWORD_URL, json=payload, headers=headers, timeout=20)
    return response


def test_superuser_password_update_and_revert():
    """
    Test that a superuser can update their own password and revert it back.
    """
    # Step 1: Authenticate with original credentials
    original_token = get_access_token(SUPERUSER_EMAIL, SUPERUSER_PASSWORD)

    # Step 2: Update password to NEW_PASSWORD
    update_resp = update_password(original_token, SUPERUSER_PASSWORD, NEW_PASSWORD)
    assert update_resp.status_code == 200, f"Password update failed: {update_resp.status_code} {update_resp.text}"
    update_json = update_resp.json()
    # The spec requires a 'message' field; verify its exact value
    assert update_json.get("message") == "Password updated successfully", (
        f"Unexpected message: {update_json.get('message')}"
    )

    # Step 3: Verify login with NEW_PASSWORD succeeds
    new_token = get_access_token(SUPERUSER_EMAIL, NEW_PASSWORD)

    # Step 4: Revert password back to original
    revert_resp = update_password(new_token, NEW_PASSWORD, SUPERUSER_PASSWORD)
    assert revert_resp.status_code == 200, f"Password revert failed: {revert_resp.status_code} {revert_resp.text}"
    revert_json = revert_resp.json()
    assert revert_json.get("message") == "Password updated successfully", (
        f"Unexpected revert message: {revert_json.get('message')}"
    )

    # Step 5: Verify login with ORIGINAL password succeeds again
    final_token = get_access_token(SUPERUSER_EMAIL, SUPERUSER_PASSWORD)
    assert final_token, "Failed to obtain token after reverting password"

    # Optional: Ensure the final token is different from the new token to confirm a fresh login
    assert final_token != new_token, "Token after revert should differ from token obtained with new password"

    # The test passes if all assertions succeed. If any step fails, the test will fail accordingly.
