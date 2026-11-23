import uuid
import random
import string
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def random_email() -> str:
    """Generate a random email address."""
    return f"{uuid.uuid4().hex[:8]}@example.com"

def random_password(length: int = 8) -> str:
    """Generate a random lowercase password."""
    return "".join(random.choices(string.ascii_lowercase, k=length))

@pytest.mark.integration
def test_normal_user_cannot_create_user():
    """
    1. Register a new normal user.
    2. Obtain an access token for that user.
    3. Attempt to create a new user with the token.
    4. Expect a 403 Forbidden response.
    """
    # Step 1: Register a new user
    signup_payload = {
        "email": random_email(),
        "password": random_password(),
        "full_name": "Test User"
    }
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=signup_payload,
        timeout=20
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_data = signup_resp.json()
    user_id = signup_data.get("id")
    assert user_id is not None, "Signup response missing user id"

    # Step 2: Log in to get access token
    login_payload = {
        "username": signup_payload["email"],
        "password": signup_payload["password"],
        "grant_type": "password"
    }
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload,
        timeout=20
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    token = login_resp.json().get("access_token")
    assert token, "Login response missing access_token"

    # Step 3: Attempt to create a new user with the normal user's token
    create_payload = {
        "email": random_email(),
        "password": random_password()
    }
    headers = {"Authorization": f"Bearer {token}"}
    create_resp = requests.post(
        f"{BASE_URL}/api/v1/users/",
        json=create_payload,
        headers=headers,
        timeout=20
    )

    # Step 4: Verify that the response status is 403 Forbidden
    assert create_resp.status_code == 403, (
        f"Expected 403 Forbidden, got {create_resp.status_code}: {create_resp.text}"
    )
