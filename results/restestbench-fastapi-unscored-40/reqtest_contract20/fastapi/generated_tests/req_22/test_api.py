import uuid
import random
import string

import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def generate_random_email() -> str:
    """Generate a unique email address for testing."""
    return f"{uuid.uuid4().hex}@example.com"


def generate_random_password(length: int = 12) -> str:
    """Generate a random alphanumeric password."""
    return "".join(random.choices(string.ascii_letters + string.digits, k=length))


@pytest.mark.timeout(TIMEOUT)
def test_superuser_can_create_user():
    """
    Test that a superuser can obtain an access token and use it to create a new user.
    The test verifies that the create-user request succeeds, the returned email matches
    the one supplied, an 'id' field is present, and 'is_active' is True.
    """
    # Step 1: Authenticate as superuser to obtain an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    login_headers = {"Content-Type": "application/x-www-form-urlencoded"}
    login_response = requests.post(
        login_url, data=login_payload, headers=login_headers, timeout=TIMEOUT
    )
    assert login_response.ok, f"Login failed with status {login_response.status_code}"
    login_json = login_response.json()
    assert "access_token" in login_json, "Login response missing access_token"

    token = login_json["access_token"]

    # Step 2: Create a new user using the superuser token
    create_user_url = f"{BASE_URL}/api/v1/users/"
    new_email = generate_random_email()
    new_password = generate_random_password()
    create_payload = {"email": new_email, "password": new_password}
    create_headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    create_response = requests.post(
        create_user_url, json=create_payload, headers=create_headers, timeout=TIMEOUT
    )
    assert create_response.ok, f"Create user failed with status {create_response.status_code}"
    user_json = create_response.json()

    # Assertions for required fields
    assert user_json.get("email") == new_email, "Returned email does not match the one supplied"
    assert "id" in user_json, "Response missing 'id' field"
    # The spec defines 'is_active' as a boolean; we assert it is True
    assert user_json.get("is_active") is True, "'is_active' is not True"

    # Optional: Verify that the returned 'id' is a valid UUID string
    # (The spec indicates format 'uuid', but we do not enforce strict validation here)
    # If strict validation is required, uncomment the following lines:
    # try:
    #     uuid_obj = uuid.UUID(user_json["id"])
    # except ValueError:
    #     pytest.fail(f"Returned id '{user_json['id']}' is not a valid UUID")

    # Note: The spec does not require 'is_superuser' or 'full_name' in the response for this operation,
    # so we do not assert their presence. If they are present, they are ignored by this test.
