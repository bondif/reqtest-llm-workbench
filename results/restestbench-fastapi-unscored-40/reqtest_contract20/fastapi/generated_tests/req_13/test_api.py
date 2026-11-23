import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds per request


def test_login_with_incorrect_password():
    """
    Test that attempting to obtain an access token with a registered user's email
    but an incorrect password returns a 400 status code and the expected detail
    message.
    """
    # Generate unique test data
    test_email = f"{uuid.uuid4()}@example.com"
    correct_password = "CorrectPassword123!"
    wrong_password = "WrongPassword123!"

    # 1. Register a new user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": test_email,
        "password": correct_password,
        # full_name is optional; omitted for brevity
    }
    signup_resp = requests.post(signup_url, json=signup_payload, timeout=TIMEOUT)
    # The OpenAPI spec documents a 200 response for successful signup
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"

    # 2. Attempt to obtain an access token with incorrect password
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": test_email,
        "password": wrong_password,
        # grant_type, scope, client_id, client_secret are optional
    }
    login_resp = requests.post(login_url, data=login_payload, timeout=TIMEOUT)

    # The requirement specifies a 400 status code for incorrect credentials
    assert login_resp.status_code == 400, (
        f"Expected status 400 for incorrect credentials, got {login_resp.status_code}"
    )

    # Parse the JSON response and verify the detail message
    try:
        login_json = login_resp.json()
    except ValueError:
        pytest.fail(f"Response is not valid JSON: {login_resp.text}")

    # The OpenAPI spec lists a 422 error for validation errors, but the requirement
    # explicitly expects a 400 with a 'detail' field. We assert accordingly.
    expected_detail = "Incorrect email or password"
    actual_detail = login_json.get("detail")
    assert actual_detail == expected_detail, (
        f"Expected detail message '{expected_detail}', got '{actual_detail}'"
    )
