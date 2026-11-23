import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def get_admin_token():
    """Obtain an OAuth2 access token for the admin user."""
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
    }
    resp = requests.post(login_url, data=payload, timeout=20)
    resp.raise_for_status()
    return resp.json()["access_token"]

def create_test_user():
    """Create a new user via the public signup endpoint."""
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    unique_email = f"testuser_{uuid.uuid4().hex}@example.com"
    payload = {
        "email": unique_email,
        "password": "TestPass123",
        "full_name": "Test User",
    }
    resp = requests.post(signup_url, json=payload, timeout=20)
    resp.raise_for_status()
    return resp.json()  # returns UserPublic dict

@pytest.fixture(scope="module")
def admin_token():
    return get_admin_token()

@pytest.fixture(scope="module")
def test_user():
    return create_test_user()

def test_retrieve_user_by_id(admin_token, test_user):
    """Verify that a registered user can be retrieved by ID using an admin token."""
    user_id = test_user["id"]
    get_url = f"{BASE_URL}/api/v1/users/{user_id}"
    headers = {"Authorization": f"Bearer {admin_token}"}
    resp = requests.get(get_url, headers=headers, timeout=20)
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}"
    data = resp.json()
    # Basic sanity checks on returned data
    assert data["id"] == user_id
    assert data["email"] == test_user["email"]
    assert data["full_name"] == test_user["full_name"]
    assert data["is_active"] is True
    assert data["is_superuser"] is False
