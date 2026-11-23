import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def _get_token(username: str, password: str) -> str:
    """Obtain an OAuth2 access token for the given credentials."""
    data = {
        "grant_type": "password",
        "username": username,
        "password": password,
        "scope": "",
        "client_id": "",
        "client_secret": "",
    }
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=data,
        timeout=20,
    )
    resp.raise_for_status()
    return resp.json()["access_token"]

@pytest.mark.timeout(30)
def test_user_registration_and_deletion():
    # 1. Register a new user with random credentials
    random_email = f"{uuid.uuid4().hex[:8]}@example.com"
    random_password = "TestPass123!"
    signup_payload = {
        "email": random_email,
        "password": random_password,
        "full_name": "Test User",
    }
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=signup_payload,
        timeout=20,
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    user_id = signup_resp.json()["id"]

    # 2. Authenticate as superuser to get a token
    super_token = _get_token("admin@example.com", "password123")
    auth_headers = {"Authorization": f"Bearer {super_token}"}

    # 3. Delete the newly created user
    delete_resp = requests.delete(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers=auth_headers,
        timeout=20,
    )
    assert delete_resp.status_code == 200, f"Delete failed: {delete_resp.text}"
    assert (
        delete_resp.json().get("message") == "User deleted successfully"
    ), "Unexpected delete message"

    # 4. Verify the user is actually deleted by attempting to log in
    login_payload = {
        "grant_type": "password",
        "username": random_email,
        "password": random_password,
    }
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload,
        timeout=20,
    )
    assert (
        login_resp.status_code == 400
    ), f"Login should fail for deleted user, got {login_resp.status_code}"
