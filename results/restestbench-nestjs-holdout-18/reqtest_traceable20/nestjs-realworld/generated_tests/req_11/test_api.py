import pytest
import requests

BASE_URL = "http://127.0.0.1:3000/api"
TIMEOUT = 20

@pytest.fixture(scope="module")
def user_credentials():
    return {
        "username": "logintest1",
        "email": "logintest1@test.com",
        "password": "correctpass123",
    }

def test_login_password_verification(user_credentials):
    # 1. Create a new user
    create_user_url = f"{BASE_URL}/users"
    create_payload = {"user": user_credentials}
    create_resp = requests.post(
        create_user_url,
        json=create_payload,
        timeout=TIMEOUT,
    )
    # The specification defines 201 as the success code for user creation.
    assert create_resp.status_code == 201, f"User creation failed: {create_resp.status_code} {create_resp.text}"
    create_json = create_resp.json()
    assert "user" in create_json, "Response missing 'user' key after creation"
    created_user = create_json["user"]
    assert created_user["email"] == user_credentials["email"], "Created user email mismatch"
    assert created_user["username"] == user_credentials["username"], "Created user username mismatch"

    # 2. Successful login with correct credentials
    login_url = f"{BASE_URL}/users/login"
    login_payload = {"user": {"email": user_credentials["email"], "password": user_credentials["password"]}}
    login_resp = requests.post(
        login_url,
        json=login_payload,
        timeout=TIMEOUT,
    )
    # Requirement explicitly expects a 201 status code for successful login
    assert login_resp.status_code == 201, f"Login with correct credentials failed: {login_resp.status_code} {login_resp.text}"
    login_json = login_resp.json()
    assert "user" in login_json, "Login response missing 'user' key"
    logged_in_user = login_json["user"]
    assert logged_in_user["email"] == user_credentials["email"], "Logged in user email mismatch"
    assert logged_in_user["username"] == user_credentials["username"], "Logged in user username mismatch"
    # Token should be a non-empty string; format is not specified in the spec
    assert "token" in logged_in_user, "Login response missing 'token'"
    assert isinstance(logged_in_user["token"], str) and logged_in_user["token"], "Token is not a valid non-empty string"

    # 3. Failed login with incorrect password
    bad_login_payload = {"user": {"email": user_credentials["email"], "password": "wrongpass456"}}
    bad_login_resp = requests.post(
        login_url,
        json=bad_login_payload,
        timeout=TIMEOUT,
    )
    # Expecting 401 Unauthorized for wrong credentials
    assert bad_login_resp.status_code == 401, f"Login with wrong password did not return 401: {bad_login_resp.status_code} {bad_login_resp.text}"
    # No further assertions on body as the spec defines an empty response for 401
    # If the response contains a body, it is not part of the requirement and is ignored.
