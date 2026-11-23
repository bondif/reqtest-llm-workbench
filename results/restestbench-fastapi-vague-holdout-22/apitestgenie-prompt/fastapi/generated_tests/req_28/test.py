import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def get_superuser_token():
    """Authenticate as superuser and return the access token."""
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "username": "admin@example.com",
        "password": "password123",
        "grant_type": "password",
    }
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    resp = requests.post(login_url, data=payload, headers=headers, timeout=20)
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    token_data = resp.json()
    assert "access_token" in token_data, "Token missing in response"
    return token_data["access_token"]

@pytest.fixture(scope="module")
def superuser_token():
    return get_superuser_token()

def create_random_user(token, email_suffix=None):
    """Create a user with a random email and return the created user data."""
    create_url = f"{BASE_URL}/api/v1/users/"
    if email_suffix is None:
        email_suffix = uuid.uuid4().hex[:8]
    email = f"user_{email_suffix}@example.com"
    payload = {
        "email": email,
        "password": "TestPass123",
        "full_name": "Test User",
    }
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    resp = requests.post(create_url, json=payload, headers=headers, timeout=20)
    assert resp.status_code == 200, f"User creation failed: {resp.text}"
    user_data = resp.json()
    assert user_data["email"] == email, "Returned email does not match"
    return user_data

def test_superuser_creates_and_retrieves_users(superuser_token):
    """Superuser creates two users and verifies they appear in the user list."""
    # Create two random users
    user1 = create_random_user(superuser_token)
    user2 = create_random_user(superuser_token)

    # Retrieve all users
    list_url = f"{BASE_URL}/api/v1/users/"
    headers = {"Authorization": f"Bearer {superuser_token}"}
    resp = requests.get(list_url, headers=headers, timeout=20)
    assert resp.status_code == 200, f"Failed to retrieve users: {resp.text}"
    users_list = resp.json()
    assert "data" in users_list and "count" in users_list, "Malformed users list response"

    # Verify count is at least 2
    assert users_list["count"] >= 2, f"User count less than expected: {users_list['count']}"

    # Extract emails from the returned data
    returned_emails = {user["email"] for user in users_list["data"]}

    # Check that both created users are present
    assert user1["email"] in returned_emails, f"Created user1 ({user1['email']}) not found in list"
    assert user2["email"] in returned_emails, f"Created user2 ({user2['email']}) not found in list"
