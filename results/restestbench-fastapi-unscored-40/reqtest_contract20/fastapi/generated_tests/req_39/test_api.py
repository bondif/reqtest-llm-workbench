import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds per request


def test_user_signup_login_delete_and_fail_login():
    # Generate unique test credentials
    test_email = f"{uuid.uuid4()}@example.com"
    test_password = "TestPassword123!"

    # 1. Register a new user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": test_email,
        "password": test_password,
        # full_name is optional; omitted to keep payload minimal
    }
    signup_response = requests.post(
        signup_url,
        json=signup_payload,
        timeout=TIMEOUT,
    )
    assert signup_response.status_code == 200, f"Signup failed: {signup_response.text}"
    signup_data = signup_response.json()
    assert signup_data.get("email") == test_email, "Signup response email mismatch"
    assert "id" in signup_data, "Signup response missing user id"

    # 2. Authenticate to obtain access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": test_email,
        "password": test_password,
    }
    login_response = requests.post(
        login_url,
        data=login_payload,
        timeout=TIMEOUT,
    )
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    login_data = login_response.json()
    access_token = login_data.get("access_token")
    assert access_token, "Login response missing access_token"

    # 3. Delete the currently authenticated user
    delete_url = f"{BASE_URL}/api/v1/users/me"
    delete_headers = {
        "Authorization": f"Bearer {access_token}",
    }
    delete_response = requests.delete(
        delete_url,
        headers=delete_headers,
        timeout=TIMEOUT,
    )
    assert delete_response.status_code == 200, f"Delete failed: {delete_response.text}"
    delete_data = delete_response.json()
    assert delete_data.get("message") == "User deleted successfully", (
        f"Unexpected delete message: {delete_data.get('message')}"
    )

    # 4. Verify that login with deleted credentials fails
    # The OpenAPI spec does not specify the exact error status code for invalid credentials,
    # but a conforming service should not return 200. We assert that the status is not 200.
    post_delete_login_response = requests.post(
        login_url,
        data=login_payload,
        timeout=TIMEOUT,
    )
    assert post_delete_login_response.status_code != 200, (
        f"Login succeeded after deletion with status {post_delete_login_response.status_code}"
    )
    # Optional: check that the response contains an error message (not required by spec)
    # error_data = post_delete_login_response.json()
    # assert "detail" in error_data or "error" in error_data, "Expected error message in response"
