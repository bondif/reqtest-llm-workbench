import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

@pytest.fixture(scope="module")
def auth_token():
    """
    Create a new user and obtain an OAuth2 access token.
    """
    # 1. Sign up a new user with a unique email
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    email = f"{uuid.uuid4()}@example.com"
    password = "Password123"
    signup_payload = {
        "email": email,
        "password": password,
        "full_name": "Test User"
    }
    resp = requests.post(signup_url, json=signup_payload, timeout=20)
    assert resp.status_code == 200, f"Signup failed: {resp.text}"
    user_data = resp.json()
    assert "id" in user_data, "Signup response missing user id"

    # 2. Log in to get an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": email,
        "password": password,
        "grant_type": "password",
        "scope": "",
        "client_id": None,
        "client_secret": None
    }
    resp = requests.post(login_url, data=login_payload, timeout=20)
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    token_data = resp.json()
    assert "access_token" in token_data, "Login response missing access_token"
    return token_data["access_token"]

def test_nonexistent_item_not_found(auth_token):
    """
    After authenticating, attempt to retrieve an item with a random UUID that
    does not exist and confirm a 404 Not Found response.
    """
    # Generate a UUID that is unlikely to exist in the database
    nonexistent_id = str(uuid.uuid4())
    item_url = f"{BASE_URL}/api/v1/items/{nonexistent_id}"
    headers = {"Authorization": f"Bearer {auth_token}"}

    resp = requests.get(item_url, headers=headers, timeout=20)

    # The API should return 404 for a missing item
    assert resp.status_code == 404, (
        f"Expected 404 for non-existent item, got {resp.status_code}: {resp.text}"
    )
