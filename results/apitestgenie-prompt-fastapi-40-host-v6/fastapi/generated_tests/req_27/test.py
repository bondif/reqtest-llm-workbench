import pytest
import requests
import random
import string
from uuid import uuid4

BASE_URL = "http://127.0.0.1:8000"

def random_email() -> str:
    return f"{uuid4().hex[:8]}@example.com"

def random_password(length: int = 8) -> str:
    return "".join(random.choice(string.ascii_lowercase) for _ in range(length))

@pytest.mark.timeout(30)
def test_normal_user_cannot_create_user():
    # 1. Register a new normal user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    user_email = random_email()
    user_password = random_password()
    signup_payload = {
        "email": user_email,
        "password": user_password,
        "full_name": "Test User"
    }
    signup_resp = requests.post(signup_url, json=signup_payload, timeout=20)
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_data = signup_resp.json()
    assert "id" in signup_data, "Signup response missing user id"

    # 2. Obtain access token
    token_url = f"{BASE_URL}/api/v1/login/access-token"
    token_payload = {
        "username": user_email,
        "password": user_password,
        "grant_type": "password",
        "scope": "",
    }
    token_resp = requests.post(token_url, data=token_payload, timeout=20)
    assert token_resp.status_code == 200, f"Token request failed: {token_resp.text}"
    token_data = token_resp.json()
    access_token = token_data.get("access_token")
    assert access_token, "No access token returned"

    # 3. Attempt to create a new user with the normal user's token
    create_user_url = f"{BASE_URL}/api/v1/users/"
    new_user_email = random_email()
    new_user_password = random_password()
    create_payload = {
        "email": new_user_email,
        "password": new_user_password
    }
    headers = {"Authorization": f"Bearer {access_token}"}
    create_resp = requests.post(create_user_url, json=create_payload, headers=headers, timeout=20)

    # 4. Verify that the response status is 403 Forbidden
    assert create_resp.status_code == 403, (
        f"Expected 403 Forbidden, got {create_resp.status_code}: {create_resp.text}"
    )
