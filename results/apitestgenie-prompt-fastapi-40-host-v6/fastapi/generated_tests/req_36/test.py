import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
SUPERUSER_EMAIL = "admin@example.com"
SUPERUSER_PASSWORD = "password123"
UPDATED_FULL_NAME = "Updated_full_name"

def test_user_update_by_superuser():
    # 1. Register a new user with random credentials
    random_email = f"{uuid.uuid4()}@example.com"
    random_password = f"Passw0rd!{uuid.uuid4().hex[:8]}"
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
    login_payload = {
        "grant_type": "password",
        "username": SUPERUSER_EMAIL,
        "password": SUPERUSER_PASSWORD,
        "scope": "",
        "client_id": None,
        "client_secret": None
    }
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload,
        timeout=20
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    token = login_resp.json()["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    # 3. Update the registered user’s full_name using superuser token
    update_payload = {"full_name": UPDATED_FULL_NAME}
    update_resp = requests.patch(
        f"{BASE_URL}/api/v1/users/{user_id}",
        json=update_payload,
        headers=auth_headers,
        timeout=20
    )
    assert update_resp.status_code == 200, f"Update failed: {update_resp.text}"
    updated_user = update_resp.json()
    assert updated_user.get("full_name") == UPDATED_FULL_NAME, (
        f"Full name not updated: {updated_user}"
    )

    # 4. Re-fetch the user to confirm persistence
    fetch_resp = requests.get(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers=auth_headers,
        timeout=20
    )
    assert fetch_resp.status_code == 200, f"Fetch failed: {fetch_resp.text}"
    fetched_user = fetch_resp.json()
    assert fetched_user.get("full_name") == UPDATED_FULL_NAME, (
        f"Persisted full name mismatch: {fetched_user}"
    )
