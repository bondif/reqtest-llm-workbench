import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def create_user(email: str, password: str, full_name: str = None) -> dict:
    """Create a new user via the public signup endpoint."""
    payload = {"email": email, "password": password}
    if full_name:
        payload["full_name"] = full_name
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=payload,
        timeout=20,
    )
    resp.raise_for_status()
    return resp.json()  # returns UserPublic

def login_user(email: str, password: str) -> str:
    """Obtain an OAuth2 access token for the given credentials."""
    data = {
        "username": email,
        "password": password,
        "grant_type": "password",
    }
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=data,
        timeout=20,
    )
    resp.raise_for_status()
    return resp.json()["access_token"]

def get_user_by_id(user_id: str, token: str) -> requests.Response:
    """Retrieve a user by ID using the provided token."""
    headers = {"Authorization": f"Bearer {token}"}
    return requests.get(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers=headers,
        timeout=20,
    )

def delete_user_by_id(user_id: str, token: str) -> requests.Response:
    """Attempt to delete a user by ID using the provided token."""
    headers = {"Authorization": f"Bearer {token}"}
    return requests.delete(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers=headers,
        timeout=20,
    )

def delete_user_me(token: str) -> requests.Response:
    """Delete the authenticated user."""
    headers = {"Authorization": f"Bearer {token}"}
    return requests.delete(
        f"{BASE_URL}/api/v1/users/me",
        headers=headers,
        timeout=20,
    )

@pytest.fixture
def users():
    """Create two distinct users and return their data."""
    # Generate unique emails
    email1 = f"user1_{uuid.uuid4().hex[:8]}@example.com"
    email2 = f"user2_{uuid.uuid4().hex[:8]}@example.com"
    password = "StrongPass123"

    user1 = create_user(email1, password, full_name="User One")
    user2 = create_user(email2, password, full_name="User Two")

    return {
        "user1": user1,
        "user2": user2,
        "password": password,
    }

def test_user_cannot_delete_another_user(users):
    """Verify that a user cannot delete another user's account."""
    # Log in as user1
    token_user1 = login_user(users["user1"]["email"], users["password"])

    # Attempt to delete user2
    resp_delete = delete_user_by_id(users["user2"]["id"], token_user1)

    # The deletion should not succeed (status code should not be 200)
    assert resp_delete.status_code != 200, (
        f"Unexpected success: {resp_delete.status_code} - {resp_delete.text}"
    )

    # Verify that user2 still exists
    resp_get = get_user_by_id(users["user2"]["id"], token_user1)
    assert resp_get.status_code == 200, (
        f"User2 should still exist but got {resp_get.status_code} - {resp_get.text}"
    )
    user2_data = resp_get.json()
    assert user2_data["email"] == users["user2"]["email"]

    # Optional: confirm that user1 can delete themselves
    resp_self_delete = delete_user_me(token_user1)
    assert resp_self_delete.status_code == 200, (
        f"User1 should be able to delete themselves but got {resp_self_delete.status_code}"
    )
