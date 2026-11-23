import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

@pytest.fixture(scope="module")
def user_token():
    """Register a new user and return an access token."""
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    login_url = f"{BASE_URL}/api/v1/login/access-token"

    # 1. Register user
    signup_payload = {
        "email": "test60@example.com",
        "password": "validpass123",
        "full_name": "Test User 60"
    }
    signup_resp = requests.post(signup_url, json=signup_payload, timeout=20)
    # If user already exists, the API may return 422; we still proceed to login.
    assert signup_resp.status_code in (200, 422), f"Signup failed: {signup_resp.text}"

    # 2. Login to get token
    login_payload = {
        "username": "test60@example.com",
        "password": "validpass123",
        "grant_type": "password",
        "scope": "",
        "client_id": None,
        "client_secret": None
    }
    login_resp = requests.post(login_url, data=login_payload, timeout=20)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    token = login_resp.json()["access_token"]
    return token

def test_invalid_uuid_item_access(user_token):
    """Attempt to GET an item with an invalid UUID and expect a 422 response."""
    invalid_id = "not-a-uuid"
    url = f"{BASE_URL}/api/v1/items/{invalid_id}"
    headers = {"Authorization": f"Bearer {user_token}"}

    resp = requests.get(url, headers=headers, timeout=20)
    assert resp.status_code == 422, f"Expected 422, got {resp.status_code}"
    # Optional: verify that the response contains a validation error detail
    try:
        error_detail = resp.json()["detail"]
        assert isinstance(error_detail, list), "Error detail should be a list"
    except (KeyError, ValueError):
        pytest.fail("Response JSON does not contain expected 'detail' field")
