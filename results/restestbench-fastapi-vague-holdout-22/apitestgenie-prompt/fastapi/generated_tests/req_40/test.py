import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def create_user(email, password, full_name, is_superuser=False):
    """Create a user via the private endpoint."""
    payload = {
        "email": email,
        "password": password,
        "full_name": full_name,
        "is_superuser": is_superuser,
    }
    resp = requests.post(f"{BASE_URL}/api/v1/private/users/", json=payload, timeout=20)
    resp.raise_for_status()
    return resp.json()  # returns UserPublic

def get_token(email, password):
    """Obtain an OAuth2 access token."""
    data = {
        "grant_type": "password",
        "username": email,
        "password": password,
    }
    resp = requests.post(f"{BASE_URL}/api/v1/login/access-token", data=data, timeout=20)
    resp.raise_for_status()
    return resp.json()["access_token"]

def get_user_me(token):
    """Retrieve the current user."""
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(f"{BASE_URL}/api/v1/users/me", headers=headers, timeout=20)
    resp.raise_for_status()
    return resp.json()

@pytest.mark.integration
def test_superuser_cannot_delete_own_account():
    # Arrange: create a superuser
    unique_id = uuid.uuid4().hex[:8]
    email = f"superuser_{unique_id}@example.com"
    password = "StrongPass123"
    full_name = "Super User"

    user = create_user(email, password, full_name, is_superuser=True)
    assert user["is_superuser"] is True

    # Authenticate as the superuser
    token = get_token(email, password)
    assert token

    headers = {"Authorization": f"Bearer {token}"}

    # Act: attempt to delete own account
    delete_resp = requests.delete(f"{BASE_URL}/api/v1/users/me", headers=headers, timeout=20)

    # Assert: deletion should be forbidden
    assert delete_resp.status_code == 403, (
        f"Expected 403 Forbidden, got {delete_resp.status_code}: {delete_resp.text}"
    )

    # Verify the user still exists
    me = get_user_me(token)
    assert me["email"] == email
    assert me["is_superuser"] is True
