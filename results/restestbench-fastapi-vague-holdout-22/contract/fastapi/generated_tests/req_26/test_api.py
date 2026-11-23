import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
LOGIN_ENDPOINT = f"{BASE_URL}/api/v1/login/access-token"
CREATE_USER_ENDPOINT = f"{BASE_URL}/api/v1/private/users/"

TIMEOUT = 20  # seconds


def get_admin_token():
    """
    Obtain an OAuth2 access token for the admin user.
    """
    data = {
        "username": "admin@example.com",
        "password": "password123",
    }
    response = requests.post(
        LOGIN_ENDPOINT,
        data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        timeout=TIMEOUT,
    )
    assert response.status_code == 200, f"Login failed: {response.status_code} {response.text}"
    token = response.json().get("access_token")
    assert token, "No access_token in login response"
    return token


def test_duplicate_user_creation_as_admin_rejected():
    """
    Duplicate creation of a user as admin (admin@example.com / password123) should be rejected.
    """
    token = get_admin_token()
    headers = {"Authorization": f"Bearer {token}"}

    # Attempt to create a user with the same email as the admin.
    payload = {
        "email": "admin@example.com",
        "password": "somepassword",
        "full_name": "Admin Duplicate",
    }

    response = requests.post(
        CREATE_USER_ENDPOINT,
        json=payload,
        headers=headers,
        timeout=TIMEOUT,
    )

    # The service should reject the duplicate with a 422 Unprocessable Entity.
    assert response.status_code == 422, (
        f"Expected 422 for duplicate user creation, got {response.status_code}: {response.text}"
    )
    # Optionally, verify that the response contains an error detail.
    json_resp = response.json()
    assert "detail" in json_resp or "message" in json_resp, (
        "Expected error detail in response for duplicate user creation"
    )
