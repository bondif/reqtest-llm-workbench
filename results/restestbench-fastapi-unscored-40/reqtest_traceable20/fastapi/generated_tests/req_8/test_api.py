import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def register_user(email: str, password: str, full_name: str = None):
    """Register a new user via the public signup endpoint."""
    payload = {
        "email": email,
        "password": password,
    }
    if full_name:
        payload["full_name"] = full_name
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=payload,
        timeout=20,
    )
    assert resp.status_code == 200, f"Signup failed: {resp.status_code} {resp.text}"
    data = resp.json()
    # Expected fields: id, email, is_active, is_superuser, full_name
    assert "id" in data, "Signup response missing 'id'"
    assert "email" in data, "Signup response missing 'email'"
    return data

def login_user(email: str, password: str):
    """Obtain an access token for a user."""
    payload = {
        "grant_type": "password",
        "username": email,
        "password": password,
    }
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=payload,
        timeout=20,
    )
    assert resp.status_code == 200, f"Login failed: {resp.status_code} {resp.text}"
    data = resp.json()
    assert "access_token" in data, "Login response missing 'access_token'"
    return data["access_token"]

def create_item(token: str, title: str, description: str = None):
    """Create an item as an authenticated user."""
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    resp = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json=payload,
        headers=headers,
        timeout=20,
    )
    assert resp.status_code == 200, f"Item creation failed: {resp.status_code} {resp.text}"
    data = resp.json()
    # Expected fields: id, title, description, owner_id
    assert "id" in data, "Item response missing 'id'"
    assert "owner_id" in data, "Item response missing 'owner_id'"
    return data

def update_item(token: str, item_id: str, title: str = None, description: str = None):
    """Attempt to update an item as an authenticated user."""
    headers = {"Authorization": f"Bearer {token}"}
    payload = {}
    if title is not None:
        payload["title"] = title
    if description is not None:
        payload["description"] = description
    resp = requests.put(
        f"{BASE_URL}/api/v1/items/{item_id}",
        json=payload,
        headers=headers,
        timeout=20,
    )
    return resp

@pytest.mark.parametrize("full_name", [None, "Test User"])
def test_item_update_permission(full_name):
    """
    Test that a user cannot update another user's item.
    """
    # Unique credentials for the first user
    email1 = f"user1_{uuid.uuid4().hex}@example.com"
    password1 = "Password123!"
    user1 = register_user(email1, password1, full_name)
    token1 = login_user(email1, password1)

    # Create an item with the first user
    item_title = f"Test Item {uuid.uuid4().hex}"
    item = create_item(token1, item_title, description="First item")
    item_id = item["id"]
    owner_id = item["owner_id"]
    # Verify that the owner_id matches the first user's id
    assert owner_id == user1["id"], "Item owner_id does not match creator's id"

    # Unique credentials for the second user
    email2 = f"user2_{uuid.uuid4().hex}@example.com"
    password2 = "Password123!"
    user2 = register_user(email2, password2)
    token2 = login_user(email2, password2)

    # Attempt to update the first user's item with the second user's token
    new_title = f"Updated Title {uuid.uuid4().hex}"
    resp = update_item(token2, item_id, title=new_title)

    # The requirement specifies a 400 status code and a specific detail message
    assert resp.status_code == 400, f"Expected status 400, got {resp.status_code}"
    resp_json = resp.json()
    # The API should return a 'detail' field with the message 'Not enough permissions'
    assert "detail" in resp_json, "Response missing 'detail' field"
    assert resp_json["detail"] == "Not enough permissions", (
        f"Expected detail 'Not enough permissions', got {resp_json['detail']}"
    )
    # If the API returns a different status or message, the test will fail, indicating a defect.
