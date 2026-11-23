import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
SIGNUP_URL = f"{BASE_URL}/api/v1/users/signup"
LOGIN_URL = f"{BASE_URL}/api/v1/login/access-token"
UPDATE_PASSWORD_URL = f"{BASE_URL}/api/v1/users/me/password"
DELETE_URL = f"{BASE_URL}/api/v1/users/me"

EMAIL = "test50@example.com"
PASSWORD = "oldpass123"
NEW_PASSWORD = "1234567"  # exactly 7 characters, below the required minimum of 8

TIMEOUT = 20  # seconds per request


def test_update_password_validation_error():
    """
    Test that attempting to update a user's password to a value that does not meet
    the minimum length requirement results in a 422 Validation Error.
    """
    # Register a new user
    signup_resp = requests.post(
        SIGNUP_URL,
        json={"email": EMAIL, "password": PASSWORD},
        timeout=TIMEOUT,
    )
    assert signup_resp.status_code == 200, (
        f"Signup failed with status {signup_resp.status_code}: {signup_resp.text}"
    )

    # Login to obtain an access token
    login_resp = requests.post(
        LOGIN_URL,
        data={
            "grant_type": "password",
            "username": EMAIL,
            "password": PASSWORD,
        },
        timeout=TIMEOUT,
    )
    assert login_resp.status_code == 200, (
        f"Login failed with status {login_resp.status_code}: {login_resp.text}"
    )
    token = login_resp.json()["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    try:
        # Attempt to update the password with a new password that is too short
        update_resp = requests.patch(
            UPDATE_PASSWORD_URL,
            json={"current_password": PASSWORD, "new_password": NEW_PASSWORD},
            headers=auth_headers,
            timeout=TIMEOUT,
        )
        # The service should return a 422 Validation Error
        assert update_resp.status_code == 422, (
            f"Expected status 422, got {update_resp.status_code}: {update_resp.text}"
        )
        # The response should contain validation details
        assert "detail" in update_resp.json(), (
            "Response JSON does not contain 'detail' key for validation errors"
        )
    finally:
        # Clean up: delete the user that was created for this test
        # The delete operation is not strictly required for the test to pass,
        # but it keeps the test environment clean for subsequent runs.
        delete_resp = requests.delete(DELETE_URL, headers=auth_headers, timeout=TIMEOUT)
        # Ignore the status code of the delete operation; if it fails, the test
        # environment may contain leftover data, but the primary test assertions
        # have already been evaluated.
        _ = delete_resp
        # Note: If the delete operation fails due to authentication or other
        # reasons, it will not affect the outcome of the test assertions above.
