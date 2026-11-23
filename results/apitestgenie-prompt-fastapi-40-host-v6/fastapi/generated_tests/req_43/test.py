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
    resp = requests.post(url, data=data, timeout=10)
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    token = resp.json().get("access_token")
    assert token, "No access_token in login response"
    return token

def get_current_user(token):
    """Retrieve current user details using the provided token."""
    url = f"{BASE_URL}/api/v1/users/me"
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(url, headers=headers, timeout=10)
    assert resp.status_code == 200, f"Failed to get user info: {resp.text}"
    return resp.json()

def delete_user_by_id(token, user_id):
    """Attempt to delete a user by id using the provided token."""
    url = f"{BASE_URL}/api/v1/users/{user_id}"
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.delete(url, headers=headers, timeout=10)
    return resp

@pytest.mark.integration
def test_superuser_cannot_delete_self():
    # Step 1: Authenticate as superuser
    token = get_superuser_token()

    # Step 2: Retrieve current user details to get the user id
    user_info = get_current_user(token)
    user_id = user_info.get("id")
    assert user_id, "User ID not found in user info"

    # Step 3: Attempt to delete the superuser by id
    resp = delete_user_by_id(token, user_id)

    # Verify the response status is 403 Forbidden
    assert resp.status_code == 403, f"Expected 403, got {resp.status_code}"

    # Verify the response JSON 'detail' field
    detail = resp.json().get("detail")
    expected_detail = "Super users are not allowed to delete themselves"
    assert detail == expected_detail, f"Expected detail '{expected_detail}', got '{detail}'"
