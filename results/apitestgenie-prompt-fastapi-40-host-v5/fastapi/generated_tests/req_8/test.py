import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def register_user(email, password="Password123!", full_name="Test User"):
    """Register a new user and return the created UserPublic dict."""
    payload = {"email": email, "password": password, "full_name": full_name}
    resp = requests.post(f"{BASE_URL}/api/v1/users/signup", json=payload, timeout=20)
    resp.raise_for_status()
    return resp.json()

def get_token(username, password="Password123!"):
    """Obtain an OAuth2 access token for the given credentials."""
    data = {
        "grant_type": "password",
        "username": username,
        "password": password,
    }
    resp = requests.post(f"{BASE_URL}/api/v1/login/access-token", data=data, timeout=20)
    resp.raise_for_status()
    return resp.json()["access_token"]

def create_item(token, title="Test Item", description="Test description"):
    """Create an item using the provided access token."""
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title, "description": description}
    resp = requests.post(f"{BASE_URL}/api/v1/items/", json=payload, headers=headers, timeout=20)
    resp.raise_for_status()
    return resp.json()  # ItemPublic

def update_item(token, item_id, title=None, description=None):
    """Attempt to update an item; returns the full response object."""
    headers = {"Authorization": f"Bearer {token}"}
    payload = {}
    if title is not None:
        payload["title"] = title
    if description is not None:
        payload["description"] = description
    resp = requests.put(f"{BASE_URL}/api/v1/items/{item_id}", json=payload, headers=headers, timeout=20)
    return resp

@pytest.mark.integration
def test_user_cannot_update_others_item():
    # Unique emails to avoid clashes
    user1_email = f"user1_{uuid.uuid4().hex[:8]}@example.com"
    user2_email = f"user2_{uuid.uuid4().hex[:8]}@example.com"

    # 1. Register first user
    user1 = register_user(user1_email, full_name="User One")
    # 2. Get token for first user
    token1 = get_token(user1_email)
    # 3. Create an item with first user
    item = create_item(token1, title="First Item", description="Owned by user1")
    item_id = item["id"]

    # 4. Register second user
    user2 = register_user(user2_email, full_name="User Two")
    # 5. Get token for second user
    token2 = get_token(user2_email)

    # 6. Attempt to update the first user's item with second user's token
    resp = update_item(token2, item_id, title="Hacked Title")

    # 7. Verify failure
    assert resp.status_code == 400, f"Expected 400, got {resp.status_code}"
    json_body = resp.json()
    assert json_body.get("detail") == "Not enough permissions", (
        f"Expected detail 'Not enough permissions', got {json_body.get('detail')}"
    )
