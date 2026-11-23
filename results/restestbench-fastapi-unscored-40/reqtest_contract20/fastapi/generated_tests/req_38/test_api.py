import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds per request


def test_update_user_email_conflict():
    """
    Test that attempting to update a user's email to an email that already exists
    results in a 409 Conflict response with the expected detail message.
    """
    # Generate unique test data
    email1 = f"user_{uuid.uuid4()}@example.com"
    email2 = f"user_{uuid.uuid4()}@example.com"
    password1 = f"Pass!{uuid.uuid4()}"
    password2 = f"Pass!{uuid.uuid4()}"

    # 1. Register first user
    signup_resp1 = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email1, "password": password1},
        timeout=TIMEOUT,
    )
    assert signup_resp1.status_code == 200, f"Signup failed: {signup_resp1.text}"
    user1_data = signup_resp1.json()
    user1_id = user1_data.get("id")
    assert user1_id, "Signup response missing user id"

    # 2. Register second user
    signup_resp2 = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email2, "password": password2},
        timeout=TIMEOUT,
    )
    assert signup_resp2.status_code == 200, f"Signup failed: {signup_resp2.text}"
    user2_data = signup_resp2.json()
    user2_id = user2_data.get("id")
    assert user2_id, "Signup response missing user id"

    # 3. Authenticate as superuser to obtain access token
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": "admin@example.com", "password": "password123"},
        timeout=TIMEOUT,
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_data = login_resp.json()
    access_token = login_data.get("access_token")
    token_type = login_data.get("token_type", "Bearer")
    assert access_token, "Login response missing access token"

    headers = {"Authorization": f"{token_type} {access_token}"}

    # 4. Attempt to update first user's email to second user's email
    update_resp = requests.patch(
        f"{BASE_URL}/api/v1/users/{user1_id}",
        json={"email": email2},
        headers=headers,
        timeout=TIMEOUT,
    )

    # The requirement specifies a 409 Conflict response
    assert update_resp.status_code == 409, (
        f"Expected 409 Conflict, got {update_resp.status_code}: {update_resp.text}"
    )

    # Verify the response body contains the expected detail message
    update_data = update_resp.json()
    detail = update_data.get("detail")
    assert detail == "User with this email already exists", (
        f"Unexpected detail message: {detail}"
    )
    # Note: The OpenAPI spec does not document the 409 response or the exact detail
    # message, but the requirement explicitly expects them. This test will fail
    # if the service does not conform to that expectation.
