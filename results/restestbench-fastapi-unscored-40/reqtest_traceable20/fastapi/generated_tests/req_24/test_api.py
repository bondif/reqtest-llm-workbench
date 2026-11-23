import uuid
import random
import string
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def random_email() -> str:
    """Generate a unique email address for testing."""
    return f"{uuid.uuid4()}@example.com"


def random_password(length: int = 12) -> str:
    """Generate a random password meeting the API's length constraints."""
    chars = string.ascii_letters + string.digits + string.punctuation
    return "".join(random.choice(chars) for _ in range(length))


@pytest.mark.timeout(TIMEOUT)
def test_user_registration_and_retrieval():
    # 1. Generate random credentials
    email = random_email()
    password = random_password()

    # 2. Register a new user
    register_url = f"{BASE_URL}/api/v1/users/signup"
    register_payload = {"email": email, "password": password}
    register_resp = requests.post(
        register_url,
        json=register_payload,
        timeout=TIMEOUT,
    )
    assert register_resp.status_code == 200, f"Registration failed: {register_resp.text}"
    register_data = register_resp.json()
    assert "id" in register_data, "Response missing 'id' field"
    assert register_data["email"] == email, "Registered email does not match"

    user_id = register_data["id"]

    # 3. Authenticate to obtain access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "grant_type": "password",
        "username": email,
        "password": password,
    }
    login_resp = requests.post(
        login_url,
        data=login_payload,
        timeout=TIMEOUT,
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_data = login_resp.json()
    assert "access_token" in login_data, "Login response missing 'access_token'"
    # The spec defaults token_type to 'bearer'; assert this to catch deviations
    assert login_data.get("token_type", "bearer") == "bearer", "Unexpected token_type"

    access_token = login_data["access_token"]

    # 4. Retrieve the created user by ID using the access token
    user_url = f"{BASE_URL}/api/v1/users/{user_id}"
    headers = {"Authorization": f"Bearer {access_token}"}
    user_resp = requests.get(
        user_url,
        headers=headers,
        timeout=TIMEOUT,
    )
    # Assert status code is in the 200-299 range
    assert 200 <= user_resp.status_code < 300, f"User retrieval failed: {user_resp.text}"
    user_data = user_resp.json()
    # Assert the response contains the expected fields
    assert "email" in user_data, "Response missing 'email' field"
    assert "id" in user_data, "Response missing 'id' field"
    assert user_data["email"] == email, "Retrieved email does not match original"
    assert user_data["id"] == user_id, "Retrieved id does not match created user id"

    # Optional: Verify that the returned id is a valid UUID string
    try:
        uuid_obj = uuid.UUID(user_data["id"])
        assert str(uuid_obj) == user_id, "UUID string mismatch"
    except ValueError:
        pytest.fail(f"Returned id is not a valid UUID: {user_data['id']}")  # pragma: no cover
