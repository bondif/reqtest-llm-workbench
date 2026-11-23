import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
LOGIN_ENDPOINT = f"{BASE_URL}/api/v1/login/access-token"
TEST_TOKEN_ENDPOINT = f"{BASE_URL}/api/v1/login/test-token"
DELETE_USER_ENDPOINT = f"{BASE_URL}/api/v1/users/{{user_id}}"

SUPERUSER_CREDENTIALS = {
    "username": "admin@example.com",
    "password": "password123",
}

def get_superuser_token():
    """Authenticate as superuser and return the access token."""
    response = requests.post(
        LOGIN_ENDPOINT,
        data=SUPERUSER_CREDENTIALS,
        timeout=20,
    )
    assert response.status_code == 200, f"Login failed: {response.text}"
    token_data = response.json()
    assert "access_token" in token_data, "Token not found in login response"
    return token_data["access_token"]

def get_current_user(token: str):
    """Retrieve current authenticated user details."""
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.post(
        TEST_TOKEN_ENDPOINT,
        headers=headers,
        timeout=20,
    )
    assert response.status_code == 200, f"Test token failed: {response.text}"
    user_data = response.json()
    assert "id" in user_data, "User ID not found in test-token response"
    return user_data

def delete_user_by_id(token: str, user_id: str):
    """Attempt to delete a user by ID."""
    headers = {"Authorization": f"Bearer {token}"}
    url = DELETE_USER_ENDPOINT.format(user_id=user_id)
    response = requests.delete(
        url,
        headers=headers,
        timeout=20,
    )
    return response

@pytest.mark.integration
def test_superuser_cannot_delete_self():
    """
    Test that a superuser cannot delete themselves.
    Steps:
    1. Authenticate as superuser to obtain token.
    2. Retrieve current user details to get user ID.
    3. Attempt to delete the user by ID.
    4. Verify 403 status and correct detail message.
    """
    # Step 1: Get token
    token = get_superuser_token()

    # Step 2: Get current user details
    user = get_current_user(token)
    user_id = user["id"]

    # Step 3: Attempt deletion
    delete_response = delete_user_by_id(token, user_id)

    # Step 4: Assertions
    assert delete_response.status_code == 403, (
        f"Expected 403 Forbidden, got {delete_response.status_code}: {delete_response.text}"
    )
    detail = delete_response.json().get("detail", "")
    expected_detail = "Super users are not allowed to delete themselves"
    assert detail == expected_detail, (
        f"Expected detail message '{expected_detail}', got '{detail}'"
    )
