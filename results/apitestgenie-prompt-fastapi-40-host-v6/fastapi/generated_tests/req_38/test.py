import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_update_user_email_conflict():
    # Helper to create a user via signup
    def signup_user(email, password, full_name=None):
        payload = {"email": email, "password": password}
        if full_name:
            payload["full_name"] = full_name
        resp = requests.post(
            f"{BASE_URL}/api/v1/users/signup",
            json=payload,
            timeout=20,
        )
        resp.raise_for_status()
        return resp.json()  # UserPublic

    # Helper to get superuser token
    def get_superuser_token(username, password):
        data = {"username": username, "password": password}
        resp = requests.post(
            f"{BASE_URL}/api/v1/login/access-token",
            data=data,
            timeout=20,
        )
        resp.raise_for_status()
        return resp.json()["access_token"]

    # Generate unique emails to avoid clashes
    email1 = f"user_{uuid.uuid4().hex[:8]}@example.com"
    email2 = f"user_{uuid.uuid4().hex[:8]}@example.com"
    password = "StrongPass123"

    # 1. Register two distinct users
    user1 = signup_user(email1, password, full_name="User One")
    user2 = signup_user(email2, password, full_name="User Two")

    # 2. Authenticate as superuser
    super_token = get_superuser_token("admin@example.com", "password123")
    auth_headers = {"Authorization": f"Bearer {super_token}"}

    # 3. Attempt to update user1's email to user2's email
    update_payload = {"email": email2}
    resp = requests.patch(
        f"{BASE_URL}/api/v1/users/{user1['id']}",
        json=update_payload,
        headers=auth_headers,
        timeout=20,
    )

    # 4. Verify conflict response
    assert resp.status_code == 409, f"Expected 409, got {resp.status_code}"
    json_resp = resp.json()
    assert (
        json_resp.get("detail") == "User with this email already exists"
    ), f"Unexpected detail: {json_resp.get('detail')}"
