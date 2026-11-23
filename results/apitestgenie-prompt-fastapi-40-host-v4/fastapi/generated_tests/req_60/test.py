import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

@pytest.fixture(scope="module")
def user_token():
    """Register a user and return an OAuth2 access token."""
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    login_url = f"{BASE_URL}/api/v1/login/access-token"

    user_data = {
        "email": "test60@example.com",
        "password": "validpass123",
        "full_name": "Test User 60"
    }

    # Register the user (ignore duplicate errors)
    resp = requests.post(signup_url, json=user_data, timeout=20)
    if resp.status_code not in (200, 422):
        pytest.fail(f"Signup failed with status {resp.status_code}: {resp.text}")

    # Login to get token
    login_data = {
        "grant_type": "password",
        "username": user_data["email"],
        "password": user_data["password"]
    }
    resp = requests.post(login_url, data=login_data, timeout=20)
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    token = resp.json()["access_token"]
    return token

def test_invalid_uuid_item_access(user_token):
    """Attempt to retrieve an item with an invalid UUID and expect a 422 error."""
    invalid_id = "not-a-uuid"
    url = f"{BASE_URL}/api/v1/items/{invalid_id}"
    headers = {"Authorization": f"Bearer {user_token}"}

    resp = requests.get(url, headers=headers, timeout=20)

    assert resp.status_code == 422, f"Expected 422, got {resp.status_code}"
    # Optional: verify that the response contains a validation error detail
    json_resp = resp.json()
    assert "detail" in json_resp, "Response missing 'detail' field"
    assert isinstance(json_resp["detail"], list), "'detail' should be a list"
