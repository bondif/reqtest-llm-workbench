import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def get_token(email: str, password: str) -> str:
    """Obtain OAuth2 token for given credentials."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "grant_type": "password",
        "username": email,
        "password": password,
    }
    resp = requests.post(url, data=payload, timeout=20)
    resp.raise_for_status()
    return resp.json()["access_token"]

def create_user(email: str, password: str, full_name: str, is_superuser: bool = False):
    """Create a user via the private endpoint."""
    url = f"{BASE_URL}/api/v1/private/users/"
    payload = {
        "email": email,
        "password": password,
        "full_name": full_name,
        "is_superuser": is_superuser,
    }
    resp = requests.post(url, json=payload, timeout=20)
    # If user already exists, ignore the error
    if resp.status_code == 422:
        # Assume duplicate email; fetch existing user
        # (In a real test, we might query the user list)
        return None
    resp.raise_for_status()
    return resp.json()

def delete_user(user_id: str, token: str):
    """Delete a user by ID using admin token."""
    url = f"{BASE_URL}/api/v1/users/{user_id}"
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.delete(url, headers=headers, timeout=20)
    resp.raise_for_status()
    return resp.json()

def create_item(title: str, description: str, token: str):
    """Create an item as the authenticated user."""
    url = f"{BASE_URL}/api/v1/items/"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title, "description": description}
    resp = requests.post(url, json=payload, headers=headers, timeout=20)
    resp.raise_for_status()
    return resp.json()

def list_items(token: str):
    """Retrieve all items."""
    url = f"{BASE_URL}/api/v1/items/"
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(url, headers=headers, timeout=20)
    resp.raise_for_status()
    return resp.json()["data"]

def get_item(item_id: str, token: str):
    """Retrieve a specific item."""
    url = f"{BASE_URL}/api/v1/items/{item_id}"
    headers = {"Authorization": f"Bearer {token}"}
    return requests.get(url, headers=headers, timeout=20)

@pytest.mark.timeout(30)
def test_admin_delete_user_cascades_items():
    # 1. Ensure admin user exists
    admin_email = "admin@example.com"
    admin_password = "password123"
    create_user(admin_email, admin_password, "Admin User", is_superuser=True)

    # 2. Log in as admin
    admin_token = get_token(admin_email, admin_password)

    # 3. Create a test user
    test_user_email = f"testuser_{uuid.uuid4().hex[:8]}@example.com"
    test_user_password = "testpass123"
    test_user = create_user(test_user_email, test_user_password, "Test User")
    assert test_user is not None, "Failed to create test user"
    test_user_id = test_user["id"]

    # 4. Log in as test user
    test_user_token = get_token(test_user_email, test_user_password)

    # 5. Create an item owned by test user
    item = create_item("Test Item", "Test Description", test_user_token)
    item_id = item["id"]

    # 6. Delete the test user as admin
    delete_user(test_user_id, admin_token)

    # 7. Verify the item is no longer present
    items = list_items(admin_token)
    owner_ids = {itm["owner_id"] for itm in items}
    assert test_user_id not in owner_ids, "Deleted user's items still exist"

    # 8. Optional: confirm that the specific item endpoint no longer returns the item
    resp = get_item(item_id, admin_token)
    assert resp.status_code != 200, f"Item {item_id} still retrievable after user deletion"

    # 9. Optional: confirm that the user endpoint no longer returns the user
    url = f"{BASE_URL}/api/v1/users/{test_user_id}"
    headers = {"Authorization": f"Bearer {admin_token}"}
    resp = requests.get(url, headers=headers, timeout=20)
    assert resp.status_code != 200, f"User {test_user_id} still retrievable after deletion"
