import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def get_superuser_token():
    """Authenticate as superuser and return the access token."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
    }
    resp = requests.post(url, data=data, timeout=20)
    resp.raise_for_status()
    return resp.json()["access_token"]

def create_user(email, password, full_name="Test User"):
    """Register a new user via the public signup endpoint."""
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {"email": email, "password": password, "full_name": full_name}
    resp = requests.post(url, json=payload, timeout=20)
    resp.raise_for_status()
    return resp.json()  # contains id, email, etc.

@pytest.fixture(scope="module")
def test_users():
    """Create two distinct users and return their data."""
    email1 = f"user_{uuid.uuid4().hex[:8]}@example.com"
    email2 = f"user_{uuid.uuid4().hex[:8]}@example.com"
    pwd = "Password123"
    user1 = create_user(email1, pwd)
    user2 = create_user(email2, pwd)
    return {"user1": user1, "user2": user2}

def test_superuser_cannot_update_email_to_existing(test_users):
    """Superuser should receive 409 when updating a user's email to an existing one."""
    token = get_superuser_token()
    headers = {"Authorization": f"Bearer {token}"}

    user1_id = test_users["user1"]["id"]
    user2_email = test_users["user2"]["email"]

    url = f"{BASE_URL}/api/v1/users/{user1_id}"
    payload = {"email": user2_email}

    resp = requests.patch(url, json=payload, headers=headers, timeout=20)

    # Assert status code 409 Conflict
    assert resp.status_code == 409, f"Expected 409, got {resp.status_code}"

    # Assert response body contains the expected detail message
    json_resp = resp.json()
    assert "detail" in json_resp, "Response JSON missing 'detail' field"
    assert json_resp["detail"] == "User with this email already exists", (
        f"Unexpected detail message: {json_resp['detail']}"
    )
