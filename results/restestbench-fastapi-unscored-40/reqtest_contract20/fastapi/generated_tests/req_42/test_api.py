import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def get_superuser_token() -> str:
    """
    Authenticate as the existing superuser and return the access token.
    """
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    response = requests.post(login_url, data=payload, timeout=TIMEOUT)
    assert response.status_code == 200, f"Login failed: {response.status_code} {response.text}"
    json_resp = response.json()
    assert "access_token" in json_resp, "Response JSON does not contain 'access_token'"
    return json_resp["access_token"]


def test_delete_nonexistent_user_returns_404_and_detail():
    """
    Authenticate as superuser, attempt to delete a non-existent user by a random UUID,
    and verify that the service returns a 404 status with the expected detail message.
    """
    token = get_superuser_token()
    headers = {"Authorization": f"Bearer {token}"}

    # Generate a random UUID that is unlikely to exist in the system
    random_user_id = uuid.uuid4()
    delete_url = f"{BASE_URL}/api/v1/users/{random_user_id}"

    delete_response = requests.delete(delete_url, headers=headers, timeout=TIMEOUT)

    # Requirement: response status must be 404
    assert delete_response.status_code == 404, (
        f"Expected status 404, got {delete_response.status_code}: {delete_response.text}"
    )

    # Requirement: response JSON must contain 'detail' field equal to 'User not found'
    delete_json = delete_response.json()
    assert "detail" in delete_json, "Response JSON does not contain 'detail' field"
    assert delete_json["detail"] == "User not found", (
        f"Expected detail 'User not found', got '{delete_json['detail']}'"
    )
