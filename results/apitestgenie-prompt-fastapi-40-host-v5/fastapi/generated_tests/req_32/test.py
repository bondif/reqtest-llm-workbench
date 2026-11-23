import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def generate_random_email():
    """Return a unique email address for testing."""
    return f"{uuid.uuid4().hex[:8]}@example.com"

@pytest.fixture
def create_user():
    """Create a user via the signup endpoint and return its credentials."""
    def _create(email, password, full_name=None):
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
    return _create

@pytest.fixture
def get_token():
    """Obtain an OAuth2 access token for a given user."""
    def _token(email, password):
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
    return _token

def test_update_email_to_existing_user(create_user, get_token):
    # 1. Register first user
    email1 = generate_random_email()
    password1 = "StrongPass123"
    user1 = create_user(email1, password1)

    # 2. Register second user
    email2 = generate_random_email()
    password2 = "StrongPass456"
    user2 = create_user(email2, password2)

    # 3. Obtain access token for the first user
    token = get_token(user1["email"], user1["password"])
    headers = {"Authorization": f"Bearer {token}"}

    # 4. Attempt to update first user's email to the second user's email
    update_payload = {"email": user2["email"]}
    resp = requests.patch(
        f"{BASE_URL}/api/v1/users/me",
        json=update_payload,
        headers=headers,
        timeout=20,
    )

    # 5. Verify the response is 409 Conflict with the expected detail message
    assert resp.status_code == 409, f"Expected 409, got {resp.status_code}"
    json_resp = resp.json()
    assert "detail" in json_resp, "Response JSON missing 'detail' field"
    assert (
        json_resp["detail"] == "User with this email already exists"
    ), f"Unexpected detail message: {json_resp['detail']}"
