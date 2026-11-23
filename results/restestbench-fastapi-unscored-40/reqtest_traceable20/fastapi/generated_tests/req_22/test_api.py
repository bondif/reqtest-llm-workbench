import uuid
import random
import string
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TOKEN_ENDPOINT = f"{BASE_URL}/api/v1/login/access-token"
CREATE_USER_ENDPOINT = f"{BASE_URL}/api/v1/users/"

SUPERUSER_EMAIL = "admin@example.com"
SUPERUSER_PASSWORD = "password123"

def generate_random_email() -> str:
    """Generate a unique email address for testing."""
    return f"{uuid.uuid4()}@example.com"

def generate_random_password(length: int = 12) -> str:
    """Generate a random password of given length."""
    chars = string.ascii_letters + string.digits
    return "".join(random.choices(chars, k=length))

@pytest.mark.timeout(30)  # Ensure the test does not hang indefinitely
def test_create_user_with_superuser_token():
    # 1. Authenticate as superuser to obtain an access token
    token_payload = {
        "username": SUPERUSER_EMAIL,
        "password": SUPERUSER_PASSWORD,
        # grant_type is optional per schema, but including it is harmless
        "grant_type": "password",
    }
    token_response = requests.post(
        TOKEN_ENDPOINT,
        data=token_payload,
        timeout=20,
    )
    # Assert that the token request succeeded (2xx)
    assert token_response.ok, f"Token request failed with status {token_response.status_code}"
    token_json = token_response.json()
    # Assert that the response contains an access token
    assert "access_token" in token_json, "Token response missing 'access_token'"
    access_token = token_json["access_token"]
    assert isinstance(access_token, str) and access_token, "Access token is not a non-empty string"

    # 2. Create a new user using the superuser token
    new_email = generate_random_email()
    new_password = generate_random_password()
    user_payload = {
        "email": new_email,
        "password": new_password,
        # is_active defaults to true; is_superuser defaults to false
    }
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }
    create_response = requests.post(
        CREATE_USER_ENDPOINT,
        json=user_payload,
        headers=headers,
        timeout=20,
    )
    # Assert that the create-user request succeeded (2xx)
    assert create_response.ok, f"Create user request failed with status {create_response.status_code}"
    create_json = create_response.json()
    # Assert that the response contains the expected fields
    assert "email" in create_json, "Create user response missing 'email'"
    assert "id" in create_json, "Create user response missing 'id'"
    assert "is_active" in create_json, "Create user response missing 'is_active'"

    # Assert that the email matches the one we sent
    assert create_json["email"] == new_email, (
        f"Email mismatch: expected {new_email}, got {create_json['email']}"
    )
    # Assert that the id is a non-empty string (UUID)
    user_id = create_json["id"]
    assert isinstance(user_id, str) and user_id, "User 'id' is not a non-empty string"
    # Optional: validate that the id is a valid UUID
    try:
        uuid_obj = uuid.UUID(user_id)
    except ValueError:
        pytest.fail(f"User 'id' is not a valid UUID: {user_id}")

    # Assert that is_active is True
    assert create_json["is_active"] is True, f"User 'is_active' is not True: {create_json['is_active']}"

    # All assertions passed; the test confirms the required behavior.
