import uuid
import random
import string
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
SUPERUSER_EMAIL = "admin@example.com"
SUPERUSER_PASSWORD = "password123"
UPDATE_FULL_NAME = "Updated_full_name"
TIMEOUT = 20  # seconds


def random_email() -> str:
    """Generate a unique email address for testing."""
    return f"{uuid.uuid4().hex}@example.com"


def random_password(length: int = 12) -> str:
    """Generate a random password."""
    chars = string.ascii_letters + string.digits + string.punctuation
    return "".join(random.choices(chars, k=length))


@pytest.mark.parametrize("unused", [None])  # placeholder to allow pytest to discover the test
def test_user_update_flow(unused):
    # 1. Register a new user with a random email and password
    signup_payload = {
        "email": random_email(),
        "password": random_password(),
        "full_name": "Test User",
    }
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=signup_payload,
        timeout=TIMEOUT,
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_data = signup_resp.json()
    # Assert that the response contains the expected fields
    assert "id" in signup_data, "Signup response missing 'id'"
    assert signup_data["email"] == signup_payload["email"], "Signup email mismatch"
    user_id = signup_data["id"]

    # 2. Authenticate as the superuser to obtain an access token
    login_payload = {
        "grant_type": "password",
        "username": SUPERUSER_EMAIL,
        "password": SUPERUSER_PASSWORD,
    }
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload,
        timeout=TIMEOUT,
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_data = login_resp.json()
    assert "access_token" in login_data, "Login response missing 'access_token'"
    token = login_data["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 3. Update the registered user by id to set full_name
    update_payload = {"full_name": UPDATE_FULL_NAME}
    update_resp = requests.patch(
        f"{BASE_URL}/api/v1/users/{user_id}",
        json=update_payload,
        headers=headers,
        timeout=TIMEOUT,
    )
    assert update_resp.status_code == 200, f"Update failed: {update_resp.text}"
    update_data = update_resp.json()
    # Verify the update response body contains the updated full_name
    assert (
        update_data.get("full_name") == UPDATE_FULL_NAME
    ), f"Updated full_name mismatch: {update_data.get('full_name')}"

    # 4. Re-fetch the user by id to verify the update persisted
    fetch_resp = requests.get(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers=headers,
        timeout=TIMEOUT,
    )
    assert fetch_resp.status_code == 200, f"Fetch failed: {fetch_resp.text}"
    fetch_data = fetch_resp.json()
    assert (
        fetch_data.get("full_name") == UPDATE_FULL_NAME
    ), f"Persisted full_name mismatch: {fetch_data.get('full_name')}"
    # Ensure the fetched user id matches the original
    assert fetch_data.get("id") == user_id, "Fetched user id mismatch"
    # Ensure the email remains unchanged
    assert fetch_data.get("email") == signup_payload["email"], "Email changed after update"

    # The test passes if all assertions succeed. Any deviation indicates a defect.
