import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def get_access_token(username: str, password: str) -> str:
    """Obtain OAuth2 access token for given credentials."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "grant_type": "password",
        "username": username,
        "password": password,
    }
    response = requests.post(url, data=data, timeout=10)
    response.raise_for_status()
    return response.json()["access_token"]

def get_current_user(token: str) -> dict:
    """Retrieve current authenticated user details."""
    url = f"{BASE_URL}/api/v1/users/me"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(url, headers=headers, timeout=10)
    response.raise_for_status()
    return response.json()

def delete_user_by_id(user_id: str, token: str) -> requests.Response:
    """Attempt to delete a user by ID."""
    url = f"{BASE_URL}/api/v1/users/{user_id}"
    headers = {"Authorization": f"Bearer {token}"}
    return requests.delete(url, headers=headers, timeout=10)

@pytest.mark.integration
def test_superuser_cannot_delete_self():
    # Step 1: Authenticate as superuser
    token = get_access_token("admin@example.com", "password123")

    # Step 2: Retrieve current user details to get the user ID
    user = get_current_user(token)
    user_id = user["id"]

    # Step 3: Attempt to delete the superuser by ID
    response = delete_user_by_id(user_id, token)

    # Verify the response status code is 403 Forbidden
    assert response.status_code == 403, f"Expected 403, got {response.status_code}"

    # Verify the response JSON contains the expected detail message
    json_resp = response.json()
    expected_detail = "Super users are not allowed to delete themselves"
    assert json_resp.get("detail") == expected_detail, (
        f"Expected detail '{expected_detail}', got '{json_resp.get('detail')}'"
    )
