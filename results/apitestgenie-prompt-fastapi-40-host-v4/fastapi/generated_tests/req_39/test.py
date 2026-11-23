import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_user_registration_login_delete_and_fail_login():
    # 1. Create a unique user
    email = f"{uuid.uuid4()}@example.com"
    password = "TestPass123!"
    signup_payload = {"email": email, "password": password, "full_name": "Test User"}
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=signup_payload,
        timeout=20
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_data = signup_resp.json()
    assert "id" in signup_data, "Signup response missing user id"

    # 2. Log in to obtain an access token
    login_payload = {"username": email, "password": password}
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload,
        timeout=20
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    token = login_resp.json().get("access_token")
    assert token, "No access token returned"

    # 3. Delete the authenticated user
    delete_resp = requests.delete(
        f"{BASE_URL}/api/v1/users/me",
        headers={"Authorization": f"Bearer {token}"},
        timeout=20
    )
    assert delete_resp.status_code == 200, f"Delete failed: {delete_resp.text}"
    delete_body = delete_resp.json()
    assert delete_body.get("message") == "User deleted successfully", (
        f"Unexpected delete message: {delete_body}"
    )

    # 4. Attempt to log in again with the same credentials
    login_again_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload,
        timeout=20
    )
    # The login should not succeed; status code should not be 200
    assert login_again_resp.status_code != 200, (
        f"Login succeeded after deletion with status {login_again_resp.status_code}"
    )
    # Optionally, check for typical failure codes (401 Unauthorized or 400 Bad Request)
    assert login_again_resp.status_code in (401, 400), (
        f"Unexpected status code after deletion: {login_again_resp.status_code}"
    )
