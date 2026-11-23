import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def register_user(email: str, password: str, full_name: str = "Test User") -> dict:
    """Register a new user via the public signup endpoint."""
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {"email": email, "password": password, "full_name": full_name}
    resp = requests.post(url, json=payload, timeout=20)
    resp.raise_for_status()
    return resp.json()

def login_user(email: str, password: str) -> str:
    """Obtain an OAuth2 access token for a user."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "grant_type": "password",
        "username": email,
        "password": password,
    }
    resp = requests.post(url, data=data, timeout=20)
    resp.raise_for_status()
    token = resp.json()["access_token"]
    return token

def create_item(token: str, title: str, description: str = "") -> dict:
    """Create an item owned by the authenticated user."""
    url = f"{BASE_URL}/api/v1/items/"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title, "description": description}
    resp = requests.post(url, json=payload, headers=headers, timeout=20)
    resp.raise_for_status()
    return resp.json()

def get_item(token: str, item_id: str) -> requests.Response:
    """Attempt to retrieve an item by ID."""
    url = f"{BASE_URL}/api/v1/items/{item_id}"
    headers = {"Authorization": f"Bearer {token}"}
    return requests.get(url, headers=headers, timeout=20)

@pytest.mark.parametrize("user_count", [2])
def test_second_user_cannot_read_others_item(user_count):
    """
    Verify that a second user cannot read another user's item.
    Confirm access is denied.
    """
    # Create first user
    email1 = f"user1_{uuid.uuid4().hex[:8]}@example.com"
    password1 = "Password123"
    register_user(email1, password1)
    token1 = login_user(email1, password1)

    # First user creates an item
    item = create_item(token1, title="Secret Item", description="Top secret")
    item_id = item["id"]

    # Create second user
    email2 = f"user2_{uuid.uuid4().hex[:8]}@example.com"
    password2 = "Password456"
    register_user(email2, password2)
    token2 = login_user(email2, password2)

    # Second user attempts to read the first user's item
    resp = get_item(token2, item_id)

    # The test must fail if the second user can read the item (status code 200)
    assert resp.status_code != 200, (
        f"Second user was able to read another user's item (status {resp.status_code}). "
        f"Response: {resp.text}"
    )
    # Optional: ensure that the response indicates an error (e.g., 401, 403, or 404)
    assert resp.status_code in {401, 403, 404}, (
        f"Unexpected status code {resp.status_code} when second user attempted to read item."
    )
