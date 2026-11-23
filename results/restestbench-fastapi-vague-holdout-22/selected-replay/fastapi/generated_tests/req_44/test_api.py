import uuid

import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


@pytest.fixture
def create_user():
    """Create a user via the public signup endpoint and return its id and access token."""
    def _create_user(email: str, password: str):
        # Sign up the user
        signup_url = f"{BASE_URL}/api/v1/users/signup"
        signup_payload = {"email": email, "password": password}
        resp = requests.post(signup_url, json=signup_payload, timeout=TIMEOUT)
        assert resp.status_code == 200, f"Signup failed: {resp.status_code} {resp.text}"
        user = resp.json()
        user_id = user["id"]

        # Obtain an access token
        login_url = f"{BASE_URL}/api/v1/login/access-token"
        login_payload = {
            "grant_type": "password",
            "username": email,
            "password": password,
            "scope": "",
        }
        resp = requests.post(login_url, data=login_payload, timeout=TIMEOUT)
        assert resp.status_code == 200, f"Login failed: {resp.status_code} {resp.text}"
        token = resp.json()["access_token"]

        return {"id": user_id, "token": token, "email": email}

    return _create_user


def test_user_cannot_delete_another_user(create_user):
    """
    Ensure that a user cannot delete another user.
    The service should return a non-200 status code (e.g., 403 Forbidden or 404 Not Found).
    """
    # Create two distinct users
    email1 = f"user_{uuid.uuid4().hex}@example.com"
    email2 = f"user_{uuid.uuid4().hex}@example.com"
    password = "Password123"

    user1 = create_user(email1, password)
    user2 = create_user(email2, password)

    # Attempt to delete user2 using user1's token
    delete_url = f"{BASE_URL}/api/v1/users/{user2['id']}"
    headers = {"Authorization": f"Bearer {user1['token']}"}
    resp = requests.delete(delete_url, headers=headers, timeout=TIMEOUT)

    # The service should not allow deletion of another user
    assert resp.status_code != 200, (
        f"User {user1['email']} was able to delete another user {user2['email']}"
    )
    # Note: The exact status code may vary (e.g., 403, 404). We only assert that it is not 200.

    # Clean up: delete both users using their own tokens
    for user in (user1, user2):
        try:
            delete_me_url = f"{BASE_URL}/api/v1/users/me"
            requests.delete(
                delete_me_url,
                headers={"Authorization": f"Bearer {user['token']}"},
                timeout=TIMEOUT,
            )
        except Exception:
            # Ignore cleanup failures; the test's main assertion has already run
            pass
