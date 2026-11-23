import uuid
import random
import string
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def generate_random_email() -> str:
    """Generate a unique email address for testing."""
    return f"{uuid.uuid4().hex[:8]}@example.com"

def generate_random_password(length: int = 12) -> str:
    """Generate a random password containing letters, digits, and punctuation."""
    chars = string.ascii_letters + string.digits + string.punctuation
    return "".join(random.choice(chars) for _ in range(length))

@pytest.mark.parametrize(
    "superuser",
    [("admin@example.com", "password123")],
    ids=["superuser_credentials"]
)
def test_create_user_with_superuser(superuser):
    """
    Test that a superuser can authenticate and create a new user.
    """
    username, password = superuser

    # 1. Obtain access token
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": username, "password": password},
        timeout=20,
    )
    assert token_resp.status_code == 200, f"Token request failed: {token_resp.text}"
    token_data = token_resp.json()
    access_token = token_data.get("access_token")
    assert access_token, "No access_token returned in token response"

    # 2. Create a new user with random credentials
    new_email = generate_random_email()
    new_password = generate_random_password()
    user_payload = {"email": new_email, "password": new_password}
    headers = {"Authorization": f"Bearer {access_token}"}

    create_resp = requests.post(
        f"{BASE_URL}/api/v1/users/",
        json=user_payload,
        headers=headers,
        timeout=20,
    )
    assert create_resp.ok, (
        f"Create user failed: {create_resp.status_code} {create_resp.text}"
    )
    user_data = create_resp.json()

    # 3. Verify response body
    assert user_data.get("email") == new_email, (
        f"Email mismatch: expected {new_email}, got {user_data.get('email')}"
    )
    assert "id" in user_data, "User ID missing in response"
    assert user_data.get("is_active") is True, (
        f"is_active expected True, got {user_data.get('is_active')}"
    )
