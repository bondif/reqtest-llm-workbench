import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def generate_random_email():
    return f"{uuid.uuid4().hex[:8]}@example.com"

@pytest.fixture
def register_user():
    """Register a user and return its credentials."""
    def _register():
        email = generate_random_email()
        password = "TestPass123"
        payload = {"email": email, "password": password}
        resp = requests.post(f"{BASE_URL}/api/v1/users/signup",
                             json=payload,
                             timeout=20)
        resp.raise_for_status()
        return {"email": email, "password": password}
    return _register

@pytest.fixture
def get_token():
    """Obtain an access token for a given user."""
    def _token(user):
        data = {
            "grant_type": "password",
            "username": user["email"],
            "password": user["password"],
        }
        resp = requests.post(f"{BASE_URL}/api/v1/login/access-token",
                             data=data,
                             timeout=20)
        resp.raise_for_status()
        return resp.json()["access_token"]
    return _token

def test_update_email_to_existing_user(register_user, get_token):
    # 1. Register first user
    user1 = register_user()
    # 2. Register second user
    user2 = register_user()
    # 3. Get token for first user
    token1 = get_token(user1)
    headers = {"Authorization": f"Bearer {token1}"}
    # 4. Attempt to update first user's email to second user's email
    update_payload = {"email": user2["email"]}
    resp = requests.patch(f"{BASE_URL}/api/v1/users/me",
                          json=update_payload,
                          headers=headers,
                          timeout=20)
    # 5. Assert 409 Conflict
    assert resp.status_code == 409, f"Expected 409, got {resp.status_code}"
    # 6. Assert detail message
    json_resp = resp.json()
    assert json_resp.get("detail") == "User with this email already exists", (
        f"Unexpected detail: {json_resp.get('detail')}"
    )
