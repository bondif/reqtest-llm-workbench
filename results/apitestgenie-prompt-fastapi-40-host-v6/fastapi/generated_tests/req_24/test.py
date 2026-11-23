import uuid
import random
import string
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def random_email() -> str:
    """Generate a unique email address."""
    return f"{uuid.uuid4().hex[:8]}@example.com"

def random_password(length: int = 12) -> str:
    """Generate a random password of given length."""
    chars = string.ascii_letters + string.digits + "!@#$%^&*()"
    return "".join(random.choice(chars) for _ in range(length))

@pytest.mark.integration
def test_user_registration_and_retrieval():
    # 1. Generate credentials
    email = random_email()
    password = random_password()

    # 2. Register the user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": email,
        "password": password,
        "full_name": "Test User"
    }
    signup_resp = requests.post(signup_url, json=signup_payload, timeout=20)
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_data = signup_resp.json()
    user_id = signup_data.get("id")
    assert user_id is not None, "Signup response missing user id"

    # 3. Authenticate to get access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": email,
        "password": password,
        "grant_type": "password",
        "scope": "",
        "client_id": None,
        "client_secret": None
    }
    login_resp = requests.post(login_url, data=login_payload, timeout=20)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    token_data = login_resp.json()
    access_token = token_data.get("access_token")
    assert access_token, "Login response missing access token"

    # 4. Retrieve the user by ID using the token
    user_url = f"{BASE_URL}/api/v1/users/{user_id}"
    headers = {"Authorization": f"Bearer {access_token}"}
    user_resp = requests.get(user_url, headers=headers, timeout=20)

    # 5. Validate response
    assert 200 <= user_resp.status_code < 300, f"Unexpected status code: {user_resp.status_code}"
    user_data = user_resp.json()
    assert user_data.get("email") == email, "Email mismatch"
    assert user_data.get("id") == user_id, "User ID mismatch"
