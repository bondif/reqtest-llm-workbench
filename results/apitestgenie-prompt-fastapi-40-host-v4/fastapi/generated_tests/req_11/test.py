import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def register_user(email: str, password: str, full_name: str = None):
    """Register a new user via /api/v1/users/signup."""
    payload = {
        "email": email,
        "password": password,
        "full_name": full_name or "Test User",
    }
    resp = requests.post(f"{BASE_URL}/api/v1/users/signup", json=payload, timeout=20)
    resp.raise_for_status()
    return resp.json()  # UserPublic

def get_token(username: str, password: str):
    """Obtain OAuth2 access token via /api/v1/login/access-token."""
    data = {
        "grant_type": "password",
        "username": username,
        "password": password,
    }
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        timeout=20,
    )
    resp.raise_for_status()
    return resp.json()["access_token"]

def create_item(token: str, title: str = "Test Item", description: str = None):
    """Create an item via /api/v1/items/."""
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    resp = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json=payload,
        headers={"Authorization": f"Bearer {token}"},
        timeout=20,
    )
    resp.raise_for_status()
    return resp.json()  # ItemPublic

@pytest.mark.integration
def test_user_cannot_delete_others_item():
    # 1. Register first user
    user1_email = f"user1_{uuid.uuid4().hex[:8]}@example.com"
    user1_password = "StrongPass123"
    register_user(user1_email, user1_password)

    # 2. Get token for first user
    token1 = get_token(user1_email, user1_password)

    # 3. Create an item with first user
    item = create_item(token1, title="Owner's Item")
    item_id = item["id"]

    # 4. Register second user
    user2_email = f"user2_{uuid.uuid4().hex[:8]}@example.com"
    user2_password = "AnotherPass456"
    register_user(user2_email, user2_password)

    # 5. Get token for second user
    token2 = get_token(user2_email, user2_password)

    # 6. Attempt to delete the item with second user's token
    delete_resp = requests.delete(
        f"{BASE_URL}/api/v1/items/{item_id}",
        headers={"Authorization": f"Bearer {token2}"},
        timeout=20,
    )

    # 7. Assert response status code and detail message
    assert delete_resp.status_code == 400, (
        f"Expected 400, got {delete_resp.status_code}: {delete_resp.text}"
    )
    json_body = delete_resp.json()
    assert "detail" in json_body, "Response JSON missing 'detail' field"
    assert json_body["detail"] == "Not enough permissions", (
        f"Unexpected detail message: {json_body['detail']}"
    )
