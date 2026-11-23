import uuid
import string
import random
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def random_email() -> str:
    return f"{uuid.uuid4().hex[:8]}@example.com"

def random_password(length: int = 12) -> str:
    chars = string.ascii_letters + string.digits + string.punctuation
    return "".join(random.choice(chars) for _ in range(length))

@pytest.mark.timeout(120)  # overall test timeout
def test_user_signup_login_delete_and_fail_login():
    # 1. Register a new user via the public signup endpoint
    signup_payload = {
        "email": random_email(),
        "password": random_password(),
        "full_name": "Test User"
    }
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=signup_payload,
        timeout=20
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_data = signup_resp.json()
    assert "id" in signup_data, "Signup response missing user id"
    assert signup_data["email"] == signup_payload["email"], "Signup email mismatch"

    # 2. Authenticate by obtaining an access token
    login_payload = {
        "grant_type": "password",
        "username": signup_payload["email"],
        "password": signup_payload["password"],
        "scope": "",
        "client_id": None,
        "client_secret": None
    }
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload,
        timeout=20
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    token_data = login_resp.json()
    assert "access_token" in token_data, "Login response missing access_token"
    access_token = token_data["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}

    # 3. Delete the currently authenticated user
    delete_resp = requests.delete(
        f"{BASE_URL}/api/v1/users/me",
        headers=headers,
        timeout=20
    )
    assert delete_resp.status_code == 200, f"Delete failed: {delete_resp.text}"
    delete_data = delete_resp.json()
    assert "message" in delete_data, "Delete response missing message field"
    assert delete_data["message"] == "User deleted successfully", (
        f"Unexpected delete message: {delete_data['message']}"
    )

    # 4. Verify that login with the deleted user's credentials fails
    # The specification does not document the exact status code for a failed login,
    # but a conforming service should not return 200. We assert that the status
    # code is not 200 to capture any failure scenario.
    failed_login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload,
        timeout=20
    )
    assert failed_login_resp.status_code != 200, (
        f"Login succeeded after deletion with status {failed_login_resp.status_code}"
    )
    # Optional: if the service returns 401 for unauthorized, we could assert that.
    # However, since the spec does not specify, we only assert non-200.
