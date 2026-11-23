import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

# Test data for the private user. The email is taken from the requirement.
PRIVATE_USER_EMAIL = "pollo@listo.com"
PRIVATE_USER_PASSWORD = "password123"
PRIVATE_USER_FULL_NAME = "Pollo Listo"

# Superuser credentials as specified in the requirement.
SUPERUSER_EMAIL = "admin@example.com"
SUPERUSER_PASSWORD = "password123"

TIMEOUT = 20  # seconds


def test_create_and_retrieve_private_user():
    """
    Test that a private user can be created and subsequently retrieved by ID.
    Also verifies that the superuser credentials are valid by logging in.
    """

    # 1. Create a private user
    create_url = f"{BASE_URL}/api/v1/private/users/"
    create_payload = {
        "email": PRIVATE_USER_EMAIL,
        "password": PRIVATE_USER_PASSWORD,
        "full_name": PRIVATE_USER_FULL_NAME,
    }
    create_resp = requests.post(
        create_url,
        json=create_payload,
        timeout=TIMEOUT,
    )
    assert create_resp.status_code == 200, f"Expected 200, got {create_resp.status_code}"
    create_data = create_resp.json()
    assert "email" in create_data, "Response missing 'email'"
    assert "id" in create_data, "Response missing 'id'"
    assert create_data["email"] == PRIVATE_USER_EMAIL, (
        f"Created email mismatch: expected {PRIVATE_USER_EMAIL}, got {create_data['email']}"
    )
    try:
        user_id = uuid.UUID(create_data["id"])
    except ValueError:
        pytest.fail(f"Returned id is not a valid UUID: {create_data['id']}")

    # 2. Verify superuser credentials by logging in
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": SUPERUSER_EMAIL,
        "password": SUPERUSER_PASSWORD,
    }
    login_resp = requests.post(
        login_url,
        data=login_payload,
        timeout=TIMEOUT,
    )
    assert login_resp.status_code == 200, f"Superuser login failed with status {login_resp.status_code}"
    login_data = login_resp.json()
    assert "access_token" in login_data, "Login response missing 'access_token'"
    access_token = login_data["access_token"]

    # 3. Retrieve the user by ID using the superuser token
    get_url = f"{BASE_URL}/api/v1/users/{user_id}"
    headers = {"Authorization": f"Bearer {access_token}"}
    get_resp = requests.get(
        get_url,
        headers=headers,
        timeout=TIMEOUT,
    )
    assert get_resp.status_code == 200, f"GET user failed with status {get_resp.status_code}"
    get_data = get_resp.json()
    assert get_data.get("email") == PRIVATE_USER_EMAIL, (
        f"Retrieved email mismatch: expected {PRIVATE_USER_EMAIL}, got {get_data.get('email')}"
    )
    assert get_data.get("full_name") == PRIVATE_USER_FULL_NAME, (
        f"Retrieved full_name mismatch: expected {PRIVATE_USER_FULL_NAME}, got {get_data.get('full_name')}"
    )
    assert get_data.get("id") == str(user_id), (
        f"Retrieved id mismatch: expected {user_id}, got {get_data.get('id')}"
    )
    # The following fields are part of the schema but not explicitly required by the requirement.
    # We assert their presence and type to ensure the response conforms to the spec.
    assert isinstance(get_data.get("is_active"), bool), "is_active should be a boolean"
    assert isinstance(get_data.get("is_superuser"), bool), "is_superuser should be a boolean"
    # full_name can be null according to the schema; we check that it is either a string or None.
    assert get_data.get("full_name") is None or isinstance(get_data.get("full_name"), str), (
        "full_name should be a string or null"
    )
    # The id field should be a valid UUID string; already validated above.
