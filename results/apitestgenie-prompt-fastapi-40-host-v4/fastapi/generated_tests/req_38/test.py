import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20

def create_superuser():
    """Create the superuser if it does not already exist."""
    url = f"{BASE_URL}/api/v1/private/users/"
    payload = {
        "email": "admin@example.com",
        "password": "password123",
        "full_name": "Admin User",
        "is_superuser": True,
    }
    # The endpoint is public; ignore errors if user already exists
    try:
        resp = requests.post(url, json=payload, timeout=TIMEOUT)
        resp.raise_for_status()
    except requests.HTTPError as exc:
        # 409 Conflict or 422 ValidationError are acceptable – user already exists
        if exc.response.status_code not in (409, 422):
            raise

def get_token(email: str, password: str) -> str:
    """Obtain an OAuth2 access token for the given credentials."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "grant_type": "password",
        "username": email,
        "password": password,
    }
    resp = requests.post(url, data=data, timeout=TIMEOUT)
    resp.raise_for_status()
    return resp.json()["access_token"]

def signup_user(email: str, password: str, full_name: str) -> dict:
    """Register a new user via the public signup endpoint."""
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {"email": email, "password": password, "full_name": full_name}
    resp = requests.post(url, json=payload, timeout=TIMEOUT)
    resp.raise_for_status()
    return resp.json()

def update_user_email(user_id: str, token: str, new_email: str) -> requests.Response:
    """Patch a user's email using the superuser token."""
    url = f"{BASE_URL}/api/v1/users/{user_id}"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"email": new_email}
    return requests.patch(url, json=payload, headers=headers, timeout=TIMEOUT)

@pytest.mark.timeout(TIMEOUT)
def test_superuser_email_conflict():
    # 1. Ensure superuser exists
    create_superuser()

    # 2. Authenticate as superuser
    token = get_token("admin@example.com", "password123")

    # 3. Register two distinct users
    email1 = f"user1_{uuid.uuid4().hex}@example.com"
    email2 = f"user2_{uuid.uuid4().hex}@example.com"
    user1 = signup_user(email1, "Password123!", "User One")
    user2 = signup_user(email2, "Password123!", "User Two")

    # 4. Attempt to update user1's email to user2's email
    resp = update_user_email(user1["id"], token, user2["email"])

    # 5. Verify conflict response
    assert resp.status_code == 409, f"Expected 409, got {resp.status_code}"
    json_resp = resp.json()
    assert "detail" in json_resp, "Response JSON missing 'detail' field"
    assert json_resp["detail"] == "User with this email already exists", (
        f"Unexpected detail message: {json_resp['detail']}"
    )
