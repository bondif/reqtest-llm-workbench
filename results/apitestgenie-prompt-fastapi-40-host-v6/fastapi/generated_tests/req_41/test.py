import uuid
import random
import string
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def random_email():
    return f"{uuid.uuid4().hex[:8]}@example.com"

def random_password():
    return "".join(random.choices(string.ascii_letters + string.digits, k=12))

@pytest.fixture(scope="module")
def superuser_token():
    """Obtain access token for the superuser."""
    data = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
        "scope": "",
        "client_id": "",
        "client_secret": "",
    }
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=data,
        timeout=20,
    )
    assert resp.status_code == 200, f"Superuser login failed: {resp.text}"
    return resp.json()["access_token"]

def test_user_registration_and_deletion(superuser_token):
    # 1. Register a new user
    email = random_email()
    password = random_password()
    user_payload = {
        "email": email,
        "password": password,
        "full_name": "Test User",
    }
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=user_payload,
        timeout=20,
    )
    assert resp.status_code == 200, f"Signup failed: {resp.text}"
    user_data = resp.json()
    user_id = user_data["id"]
    assert user_id, "User ID not returned"

    # 2. Delete the user as superuser
    headers = {"Authorization": f"Bearer {superuser_token}"}
    delete_resp = requests.delete(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers=headers,
        timeout=20,
    )
    assert delete_resp.status_code == 200, f"Delete failed: {delete_resp.text}"
    delete_body = delete_resp.json()
    assert delete_body.get("message") == "User deleted successfully", (
        f"Unexpected delete message: {delete_body}"
    )

    # 3. Verify deletion by attempting to log in as the deleted user
    login_data = {
        "grant_type": "password",
        "username": email,
        "password": password,
        "scope": "",
        "client_id": "",
        "client_secret": "",
    }
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_data,
        timeout=20,
    )
    # The spec does not define a 400 for wrong credentials, but the requirement expects it.
    assert login_resp.status_code == 400, (
        f"Expected login to fail with 400, got {login_resp.status_code}: {login_resp.text}"
    )
