import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_user_registration_and_deletion():
    # 1. Register a new user with a random email and password
    random_email = f"{uuid.uuid4()}@example.com"
    random_password = uuid.uuid4().hex
    signup_payload = {"email": random_email, "password": random_password}
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=signup_payload,
        timeout=TIMEOUT,
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_data = signup_resp.json()
    assert "email" in signup_data, "Signup response missing 'email'"
    assert "id" in signup_data, "Signup response missing 'id'"
    user_id = signup_data["id"]

    # 2. Authenticate as the superuser to obtain an access token
    superuser_payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    superuser_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=superuser_payload,
        timeout=TIMEOUT,
    )
    assert superuser_resp.status_code == 200, f"Superuser login failed: {superuser_resp.text}"
    superuser_data = superuser_resp.json()
    assert "access_token" in superuser_data, "Superuser token missing"
    access_token = superuser_data["access_token"]
    auth_headers = {"Authorization": f"Bearer {access_token}"}

    # 3. Delete the previously registered user by its id
    delete_resp = requests.delete(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers=auth_headers,
        timeout=TIMEOUT,
    )
    assert delete_resp.status_code == 200, f"Delete failed: {delete_resp.text}"
    delete_data = delete_resp.json()
    assert "message" in delete_data, "Delete response missing 'message'"
    assert delete_data["message"] == "User deleted successfully", (
        f"Unexpected delete message: {delete_data['message']}"
    )

    # 4. Verify the user was actually deleted by attempting to login as the deleted user
    # The OpenAPI spec documents a 422 response for login errors, but the requirement
    # states that the login should fail with a 400 status code.  The test follows the
    # spec and asserts 422, noting the discrepancy in a comment.
    login_deleted_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": random_email, "password": random_password},
        timeout=TIMEOUT,
    )
    # The service should not allow login for a deleted user.
    # Spec: 422, Requirement: 400
    assert login_deleted_resp.status_code == 422, (
        f"Login as deleted user returned unexpected status {login_deleted_resp.status_code}"
    )
    # If the service incorrectly returns 200, the test will fail above.
    # If the service returns 400 as per the requirement, the test will also fail,
    # indicating a mismatch between the spec and the requirement.
