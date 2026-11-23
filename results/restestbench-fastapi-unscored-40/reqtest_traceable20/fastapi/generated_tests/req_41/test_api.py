import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds per request


def test_user_registration_and_deletion():
    # 1. Register a new user with a random email and password
    random_email = f"{uuid.uuid4()}@example.com"
    password = "TestPass123!"
    register_payload = {
        "email": random_email,
        "password": password,
        "full_name": "Test User"
    }
    register_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=register_payload,
        timeout=TIMEOUT
    )
    assert register_resp.status_code == 200, f"Registration failed: {register_resp.text}"
    register_data = register_resp.json()
    assert "id" in register_data, "Response missing user id after registration"
    user_id = register_data["id"]

    # 2. Authenticate as the superuser to obtain an access token
    superuser_payload = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
        "scope": "",
        "client_id": None,
        "client_secret": None
    }
    superuser_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=superuser_payload,
        timeout=TIMEOUT
    )
    assert superuser_resp.status_code == 200, f"Superuser login failed: {superuser_resp.text}"
    superuser_data = superuser_resp.json()
    assert "access_token" in superuser_data, "Superuser token missing in response"
    access_token = superuser_data["access_token"]
    auth_header = {"Authorization": f"Bearer {access_token}"}

    # 3. Delete the previously registered user by its id
    delete_resp = requests.delete(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers=auth_header,
        timeout=TIMEOUT
    )
    assert delete_resp.status_code == 200, f"Delete user failed: {delete_resp.text}"
    delete_data = delete_resp.json()
    assert "message" in delete_data, "Delete response missing 'message' field"
    assert delete_data["message"] == "User deleted successfully", (
        f"Unexpected delete message: {delete_data['message']}"
    )

    # 4. Verify the user was actually deleted by attempting to login as the deleted user
    deleted_user_payload = {
        "grant_type": "password",
        "username": random_email,
        "password": password,
        "scope": "",
        "client_id": None,
        "client_secret": None
    }
    login_deleted_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=deleted_user_payload,
        timeout=TIMEOUT
    )
    # The requirement specifies that this should fail with status code 400
    assert login_deleted_resp.status_code == 400, (
        f"Expected 400 when logging in as deleted user, got {login_deleted_resp.status_code}"
    )
    # Note: The OpenAPI spec does not document a 400 response for this endpoint,
    # but the requirement explicitly expects it. If the service returns a different
    # error code (e.g., 401 or 422), this test will fail, indicating a defect.
