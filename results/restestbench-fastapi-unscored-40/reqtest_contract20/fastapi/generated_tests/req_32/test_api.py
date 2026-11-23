import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds per request

@pytest.mark.timeout(TIMEOUT)
def test_update_user_email_conflict():
    """
    Test that attempting to update a user's email to an email already registered
    results in a 409 Conflict response with the expected detail message.
    """
    # Generate unique emails for two users
    first_email = f"{uuid.uuid4()}@example.com"
    second_email = f"{uuid.uuid4()}@example.com"
    password = "Password123!"

    # Register the first user
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": first_email, "password": password},
        timeout=TIMEOUT,
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    first_user = signup_resp.json()
    first_user_id = first_user["id"]

    # Register the second user
    signup_resp2 = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": second_email, "password": password},
        timeout=TIMEOUT,
    )
    assert signup_resp2.status_code == 200, f"Signup failed: {signup_resp2.text}"
    second_user = signup_resp2.json()
    second_user_id = second_user["id"]

    # Obtain an access token for the first user
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": first_email, "password": password},
        timeout=TIMEOUT,
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    token = login_resp.json()["access_token"]

    # Attempt to update the first user's email to the second user's email
    headers = {"Authorization": f"Bearer {token}"}
    update_resp = requests.patch(
        f"{BASE_URL}/api/v1/users/{first_user_id}",
        json={"email": second_email},
        headers=headers,
        timeout=TIMEOUT,
    )

    # The requirement explicitly expects a 409 Conflict response
    assert update_resp.status_code == 409, (
        f"Expected 409 Conflict, got {update_resp.status_code}: {update_resp.text}"
    )

    # Verify the response body contains the expected detail message
    update_json = update_resp.json()
    assert "detail" in update_json, "Response JSON missing 'detail' field"
    assert (
        update_json["detail"] == "User with this email already exists"
    ), f"Unexpected detail message: {update_json['detail']}"
