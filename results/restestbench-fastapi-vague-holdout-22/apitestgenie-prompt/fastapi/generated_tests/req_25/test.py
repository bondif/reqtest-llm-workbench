import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20

def create_user(email: str, password: str = "Password123", full_name: str = None):
    """Create a user via the public signup endpoint."""
    payload = {"email": email, "password": password}
    if full_name:
        payload["full_name"] = full_name
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=payload,
        timeout=TIMEOUT,
    )
    resp.raise_for_status()
    return resp.json()  # contains at least 'id' and 'email'

def get_token(email: str, password: str = "Password123"):
    """Obtain an OAuth2 access token for the given user."""
    data = {"username": email, "password": password}
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=data,
        timeout=TIMEOUT,
    )
    resp.raise_for_status()
    return resp.json()["access_token"]

def auth_headers(token: str):
    """Return headers with the bearer token."""
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture
def users():
    """Create two distinct users and return their data."""
    # Generate unique emails
    email_a = f"{uuid.uuid4()}@example.com"
    email_b = f"{uuid.uuid4()}@example.com"

    user_a = create_user(email_a, full_name="User A")
    user_b = create_user(email_b, full_name="User B")

    return {"a": user_a, "b": user_b}

def test_user_cannot_retrieve_other_user(users):
    """A logged‑in user should not be able to fetch another user's details."""
    # Login as user A
    token_a = get_token(users["a"]["email"])
    headers_a = auth_headers(token_a)

    # Verify that user A can retrieve their own profile
    resp_me = requests.get(
        f"{BASE_URL}/api/v1/users/me",
        headers=headers_a,
        timeout=TIMEOUT,
    )
    assert resp_me.status_code == 200, "User A should be able to access /me"
    data_me = resp_me.json()
    assert data_me["id"] == users["a"]["id"], "Returned ID should match user A"

    # Attempt to retrieve user B's profile
    resp_other = requests.get(
        f"{BASE_URL}/api/v1/users/{users['b']['id']}",
        headers=headers_a,
        timeout=TIMEOUT,
    )
    # The API should not return 200 for another user's data
    assert resp_other.status_code != 200, (
        f"Expected non-200 status when accessing another user's data, got {resp_other.status_code}"
    )
    # Optionally, check for a 403 or 404 if the implementation uses those
    assert resp_other.status_code in (403, 404, 401), (
        f"Unexpected status code {resp_other.status_code} when accessing another user's data"
    )
