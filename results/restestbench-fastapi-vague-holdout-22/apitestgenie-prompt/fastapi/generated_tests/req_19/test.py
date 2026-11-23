import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

SUPERUSER_EMAIL = "admin@example.com"
SUPERUSER_PASSWORD = "password123"

PRIVATE_USER_DATA = {
    "email": "pollo@listo.com",
    "password": "password123",
    "full_name": "Pollo Listo",
    # is_verified defaults to False
}

def get_superuser_token():
    """Obtain an OAuth2 access token for the superuser."""
    token_url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "grant_type": "password",
        "username": SUPERUSER_EMAIL,
        "password": SUPERUSER_PASSWORD,
        "scope": "",
    }
    response = requests.post(token_url, data=payload, timeout=20)
    assert response.status_code == 200, f"Token request failed: {response.text}"
    token_data = response.json()
    assert "access_token" in token_data, "No access_token in response"
    return token_data["access_token"]

def test_create_and_retrieve_private_user():
    # Step 1: Authenticate as superuser
    token = get_superuser_token()
    headers = {"Authorization": f"Bearer {token}"}

    # Step 2: Create a private user
    create_url = f"{BASE_URL}/api/v1/private/users/"
    create_resp = requests.post(create_url, json=PRIVATE_USER_DATA, timeout=20)
    assert create_resp.status_code == 200, f"Create user failed: {create_resp.text}"
    created_user = create_resp.json()
    user_id = created_user.get("id")
    assert user_id is not None, "Created user has no ID"

    try:
        # Step 3: Retrieve the user by ID
        get_url = f"{BASE_URL}/api/v1/users/{user_id}"
        get_resp = requests.get(get_url, headers=headers, timeout=20)
        assert get_resp.status_code == 200, f"Get user failed: {get_resp.text}"
        retrieved_user = get_resp.json()

        # Step 4: Validate retrieved data
        assert retrieved_user["email"] == PRIVATE_USER_DATA["email"], "Email mismatch"
        assert retrieved_user["full_name"] == PRIVATE_USER_DATA["full_name"], "Full name mismatch"
        assert retrieved_user["is_active"] is True, "User should be active"
        assert retrieved_user["is_superuser"] is False, "User should not be superuser"
    finally:
        # Step 5: Clean up – delete the created user
        delete_url = f"{BASE_URL}/api/v1/users/{user_id}"
        delete_resp = requests.delete(delete_url, headers=headers, timeout=20)
        assert delete_resp.status_code == 200, f"Delete user failed: {delete_resp.text}"
