import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds per request


def test_user_email_conflict_update():
    """
    Test that attempting to update a user's email to an email that already exists
    results in a 409 Conflict response with the expected detail message.
    """
    # Generate unique test data for two users
    email1 = f"user_{uuid.uuid4().hex}@example.com"
    email2 = f"user_{uuid.uuid4().hex}@example.com"
    password = "Password123!"  # satisfies length constraints

    user1_payload = {"email": email1, "password": password, "full_name": "User One"}
    user2_payload = {"email": email2, "password": password, "full_name": "User Two"}

    # Register first user
    resp1 = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=user1_payload,
        timeout=TIMEOUT,
    )
    assert resp1.status_code == 200, f"Signup for user1 failed: {resp1.text}"
    user1 = resp1.json()
    assert user1.get("email") == email1, "Returned email for user1 does not match"
    assert "id" in user1, "User1 response missing 'id' field"
    user1_id = user1["id"]

    # Register second user
    resp2 = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=user2_payload,
        timeout=TIMEOUT,
    )
    assert resp2.status_code == 200, f"Signup for user2 failed: {resp2.text}"
    user2 = resp2.json()
    assert user2.get("email") == email2, "Returned email for user2 does not match"
    assert "id" in user2, "User2 response missing 'id' field"
    user2_id = user2["id"]

    # Ensure the two users are distinct
    assert user1_id != user2_id, "User IDs should be distinct"

    # Authenticate as superuser to obtain access token
    login_payload = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
    }
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload,
        timeout=TIMEOUT,
    )
    assert login_resp.status_code == 200, f"Superuser login failed: {login_resp.text}"
    token_data = login_resp.json()
    assert "access_token" in token_data, "Login response missing 'access_token'"
    access_token = token_data["access_token"]
    assert isinstance(access_token, str) and access_token, "Access token is invalid"

    # Attempt to update user1's email to user2's email using superuser token
    update_payload = {"email": email2}
    update_resp = requests.patch(
        f"{BASE_URL}/api/v1/users/{user1_id}",
        json=update_payload,
        headers={"Authorization": f"Bearer {access_token}"},
        timeout=TIMEOUT,
    )

    # Verify the response status is 409 Conflict
    assert update_resp.status_code == 409, (
        f"Expected status 409, got {update_resp.status_code}: {update_resp.text}"
    )

    # Verify the response body contains the expected detail message
    update_json = update_resp.json()
    assert isinstance(update_json, dict), "Response body is not JSON"
    assert "detail" in update_json, "Response JSON missing 'detail' field"
    expected_detail = "User with this email already exists"
    assert (
        update_json["detail"] == expected_detail
    ), f"Expected detail '{expected_detail}', got '{update_json['detail']}'"
    # End of test
