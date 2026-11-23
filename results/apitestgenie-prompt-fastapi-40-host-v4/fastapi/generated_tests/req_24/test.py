import requests
import pytest
import uuid
import random
import string

BASE_URL = "http://127.0.0.1:8000"

def random_email() -> str:
    """Generate a unique email address."""
    return f"{uuid.uuid4()}@example.com"

def random_password(length: int = 12) -> str:
    """Generate a random alphanumeric password."""
    chars = string.ascii_letters + string.digits
    return "".join(random.choices(chars, k=length))

@pytest.mark.timeout(30)
def test_user_registration_and_retrieval():
    # 1. Generate credentials
    email = random_email()
    password = random_password()
    full_name = "Test User"

    # 2. Register user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {"email": email, "password": password, "full_name": full_name}
    signup_resp = requests.post(signup_url, json=signup_payload, timeout=20)
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_data = signup_resp.json()
    user_id = signup_data.get("id")
    assert user_id is not None, "Signup response missing 'id'"

    # 3. Authenticate to get token
    token_url = f"{BASE_URL}/api/v1/login/access-token"
    token_payload = {
        "grant_type": "password",
        "username": email,
        "password": password,
        "scope": "",
    }
    token_resp = requests.post(token_url, data=token_payload, timeout=20)
    assert token_resp.status_code == 200, f"Token request failed: {token_resp.text}"
    token_data = token_resp.json()
    access_token = token_data.get("access_token")
    assert access_token, "Token response missing 'access_token'"

    # 4. Retrieve user by ID
    get_user_url = f"{BASE_URL}/api/v1/users/{user_id}"
    headers = {"Authorization": f"Bearer {access_token}"}
    get_resp = requests.get(get_user_url, headers=headers, timeout=20)
    assert 200 <= get_resp.status_code < 300, (
        f"Get user failed with status {get_resp.status_code}"
    )
    get_data = get_resp.json()
    assert get_data.get("email") == email, (
        f"Email mismatch: expected {email}, got {get_data.get('email')}"
    )
    assert get_data.get("id") == user_id, (
        f"ID mismatch: expected {user_id}, got {get_data.get('id')}"
    )
