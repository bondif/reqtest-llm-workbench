import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def random_email():
    """Generate a unique email address for testing."""
    return f"{uuid.uuid4().hex[:8]}@example.com"

@pytest.fixture
def create_user():
    """Create a user and return its credentials."""
    def _create_user(email, password, full_name=None):
        payload = {"email": email, "password": password}
        if full_name:
            payload["full_name"] = full_name
        resp = requests.post(
            f"{BASE_URL}/api/v1/users/signup",
            json=payload,
            timeout=20,
        )
        resp.raise_for_status()
        return {"email": email, "password": password, "id": resp.json()["id"]}
    return _create_user

@pytest.fixture
def get_token():
    """Obtain an access token for a given user."""
    def _get_token(email, password):
        data = {
            "grant_type": "password",
            "username": email,
            "password": password,
        }
        resp = requests.post(
            f"{BASE_URL}/api/v1/login/access-token",
            data=data,
            timeout=20,
        )
        resp.raise_for_status()
        return resp.json()["access_token"]
    return _get_token

def test_update_email_to_existing_user(create_user, get_token):
    # 1. Register first user
    first_email = random_email()
    first_password = "StrongPass123"
    first_user = create_user(first_email, first_password)

    # 2. Register second user with a different email
    second_email = random_email()
    second_password = "StrongPass456"
    second_user = create_user(second_email, second_password)

    # 3. Obtain access token for the first user
    token = get_token(first_email, first_password)
    headers = {"Authorization": f"Bearer {token}"}

    # 4. Attempt to update first user's email to second user's email
    update_payload = {"email": second_email}
    resp = requests.patch(
        f"{BASE_URL}/api/v1/users/me",
        json=update_payload,
        headers=headers,
        timeout=20,
    )

    # 5. Verify the response is 409 Conflict with the expected detail message
    assert resp.status_code == 409, (
        f"Expected status 409, got {resp.status_code}. "
        f"Response body: {resp.text}"
    )
    json_resp = resp.json()
    assert json_resp.get("detail") == "User with this email already exists", (
        f"Expected detail message not found. Got: {json_resp}"
    )
