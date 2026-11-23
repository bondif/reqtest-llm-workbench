import pytest
import requests

BASE_URL = "http://127.0.0.1:3000"
TIMEOUT = 20  # seconds

@pytest.mark.timeout(TIMEOUT)
def test_user_login_flow():
    # Test data
    username = "logintest1"
    email = "logintest1@test.com"
    correct_password = "correctpass123"
    wrong_password = "wrongpass456"

    headers = {"Content-Type": "application/json"}

    # 1. Create a new user
    create_payload = {
        "user": {
            "username": username,
            "email": email,
            "password": correct_password
        }
    }
    create_resp = requests.post(
        f"{BASE_URL}/users",
        json=create_payload,
        headers=headers,
        timeout=TIMEOUT
    )
    assert create_resp.status_code == 201, f"Expected 201 on user creation, got {create_resp.status_code}"
    create_data = create_resp.json()
    assert "user" in create_data, "Response missing 'user' key after creation"
    created_user = create_data["user"]
    assert created_user.get("email") == email, "Created user email mismatch"
    assert created_user.get("username") == username, "Created user username mismatch"

    # 2. Successful login with correct credentials
    login_payload = {
        "user": {
            "email": email,
            "password": correct_password
        }
    }
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json=login_payload,
        headers=headers,
        timeout=TIMEOUT
    )
    assert login_resp.status_code == 201, f"Expected 201 on successful login, got {login_resp.status_code}"
    login_data = login_resp.json()
    assert "user" in login_data, "Response missing 'user' key after login"
    logged_in_user = login_data["user"]
    assert logged_in_user.get("email") == email, "Logged-in user email mismatch"
    assert logged_in_user.get("username") == username, "Logged-in user username mismatch"
    token = logged_in_user.get("token")
    assert token is not None, "Token missing in login response"
    assert isinstance(token, str) and token.strip(), "Token should be a non-empty string"

    # 3. Failed login with incorrect password
    bad_login_payload = {
        "user": {
            "email": email,
            "password": wrong_password
        }
    }
    bad_login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json=bad_login_payload,
        headers=headers,
        timeout=TIMEOUT
    )
    assert bad_login_resp.status_code == 401, f"Expected 401 on failed login, got {bad_login_resp.status_code}"
    # No further assertions on body for failure, as spec does not define it.
