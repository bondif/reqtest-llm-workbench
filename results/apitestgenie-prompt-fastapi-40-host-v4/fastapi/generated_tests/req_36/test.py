import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_user_update_by_superuser():
    # 1. Register a new user with random credentials
    random_email = f"{uuid.uuid4()}@example.com"
    random_password = "TestPass123"
    signup_payload = {
        "email": random_email,
        "password": random_password,
        "full_name": None
    }
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=signup_payload,
        timeout=20
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    user_data = signup_resp.json()
    user_id = user_data["id"]

    # 2. Authenticate as superuser to obtain access token
    token_payload = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
        "scope": "",
        "client_id": None,
        "client_secret": None
    }
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=token_payload,
        timeout=20
    )
    assert token_resp.status_code == 200, f"Token request failed: {token_resp.text}"
    token = token_resp.json()["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    # 3. Update the registered user via superuser
    update_payload = {"full_name": "Updated_full_name"}
    update_resp = requests.patch(
        f"{BASE_URL}/api/v1/users/{user_id}",
        json=update_payload,
        headers=auth_headers,
        timeout=20
    )
    assert update_resp.status_code == 200, f"Update failed: {update_resp.text}"
    updated_user = update_resp.json()
    assert updated_user["full_name"] == "Updated_full_name", (
        f"Full name not updated, got: {updated_user['full_name']}"
    )

    # 4. Re-fetch the user to confirm persistence
    get_resp = requests.get(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers=auth_headers,
        timeout=20
    )
    assert get_resp.status_code == 200, f"Get user failed: {get_resp.text}"
    fetched_user = get_resp.json()
    assert fetched_user["full_name"] == "Updated_full_name", (
        f"Persisted full name mismatch, got: {fetched_user['full_name']}"
    )
