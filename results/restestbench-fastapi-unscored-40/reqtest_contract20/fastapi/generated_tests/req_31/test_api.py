import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
LOGIN_URL = f"{BASE_URL}/api/v1/login/access-token"
UPDATE_PASSWORD_URL = f"{BASE_URL}/api/v1/users/me/password"

# Credentials for the built‑in admin account
ADMIN_USERNAME = "admin@example.com"
ADMIN_PASSWORD = "password123"

# Timeout for each HTTP request (seconds)
REQUEST_TIMEOUT = 20


def test_admin_password_change_with_incorrect_current_password():
    """
    Test that attempting to change the password with an incorrect current password
    returns a 400 status code and a detail message 'Incorrect password'.
    """
    # 1. Sign in to obtain an access token
    login_payload = {
        "username": ADMIN_USERNAME,
        "password": ADMIN_PASSWORD,
    }
    login_response = requests.post(
        LOGIN_URL,
        data=login_payload,
        timeout=REQUEST_TIMEOUT,
    )
    assert login_response.status_code == 200, (
        f"Login failed with status {login_response.status_code}: {login_response.text}"
    )
    login_json = login_response.json()
    assert "access_token" in login_json, "Login response missing access_token"
    token = login_json["access_token"]

    # 2. Prepare a random password that is guaranteed not to match the real password
    random_password = str(uuid.uuid4())
    assert random_password != ADMIN_PASSWORD, "Random password accidentally matched real password"

    # 3. Attempt to change the password using the random password as both current and new
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "current_password": random_password,
        "new_password": random_password,
    }
    update_response = requests.patch(
        UPDATE_PASSWORD_URL,
        json=payload,
        headers=headers,
        timeout=REQUEST_TIMEOUT,
    )

    # 4. Assert the response status code is 400
    assert update_response.status_code == 400, (
        f"Expected status 400, got {update_response.status_code}: {update_response.text}"
    )

    # 5. Assert the response body contains the expected detail message
    # Note: The OpenAPI spec does not define a 'detail' field for this error,
    # but the implementation is expected to return it.
    update_json = update_response.json()
    assert (
        update_json.get("detail") == "Incorrect password"
    ), f"Expected detail 'Incorrect password', got {update_json.get('detail')}"
