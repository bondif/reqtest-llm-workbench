import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

@pytest.fixture(scope="module")
def user_token():
    """
    Create a user and return an OAuth2 access token for that user.
    """
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    login_url = f"{BASE_URL}/api/v1/login/access-token"

    user_data = {
        "email": "test50@example.com",
        "password": "oldpass123",
        "full_name": "Test User 50"
    }

    # Register the user
    resp = requests.post(signup_url, json=user_data, timeout=20)
    # If the user already exists, ignore the error and proceed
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

def test_password_update_validation_error(user_token):
    """
    Verify that attempting to set a 7‑character password results in a 422 validation error.
    """
    update_url = f"{BASE_URL}/api/v1/users/me/password"
    headers = {
        "Authorization": f"Bearer {user_token}",
        "Content-Type": "application/json"
    }
    payload = {
        "current_password": "oldpass123",
        "new_password": "1234567"  # 7 characters, below the required 8
    }

    resp = requests.patch(update_url, json=payload, headers=headers, timeout=20)
    assert resp.status_code == 422, f"Expected 422, got {resp.status_code}: {resp.text}"
