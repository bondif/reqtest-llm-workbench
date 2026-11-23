import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def get_admin_token():
    """Authenticate as admin and return the access token."""
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
    }
    response = requests.post(login_url, data=payload, timeout=20)
    assert response.status_code == 200, f"Login failed: {response.status_code} {response.text}"
    token = response.json().get("access_token")
    assert token, "No access_token in login response"
    return token

def test_admin_update_nonexistent_user_fails():
    """
    Test that an admin attempting to update a user with a random UUID fails.
    The test asserts that the response status code is not 200, indicating failure.
    """
    token = get_admin_token()
    random_user_id = str(uuid.uuid4())
    update_url = f"{BASE_URL}/api/v1/users/{random_user_id}"
    headers = {"Authorization": f"Bearer {token}"}
    # Use minimal valid update payload
    payload = {"full_name": "Test User"}
    response = requests.patch(update_url, json=payload, headers=headers, timeout=20)

    # The operation is expected to fail because the user does not exist.
    # The OpenAPI spec does not document a 404 response for this endpoint,
    # but a failure is indicated by any status code other than 200.
    assert response.status_code != 200, (
        f"Expected failure when updating non-existent user, "
        f"but got status {response.status_code}: {response.text}"
    )
    # Optional: if the service returns 404 or 422, we can assert that explicitly.
    # However, since those codes are not documented for this operation, we only
    # assert that the status is not 200. If the service incorrectly returns 200,
    # this test will fail, indicating a defect.
