import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_superuser_item_lifecycle():
    # 1. Authenticate as superuser
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
    }
    login_resp = requests.post(login_url, data=login_payload, timeout=20)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    token = login_resp.json().get("access_token")
    assert token, "No access token received"

    auth_headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }

    # 2. Create a new item
    create_url = f"{BASE_URL}/api/v1/items/"
    item_payload = {
        "title": "Test Item",
        "description": "This is a test item",
    }
    create_resp = requests.post(create_url, json=item_payload, headers=auth_headers, timeout=20)
    assert create_resp.status_code == 200, f"Item creation failed: {create_resp.text}"
    created_item = create_resp.json()
    item_id = created_item.get("id")
    assert item_id, "Created item has no ID"

    # 3. Delete the created item
    delete_url = f"{BASE_URL}/api/v1/items/{item_id}"
    delete_resp = requests.delete(delete_url, headers=auth_headers, timeout=20)
    assert delete_resp.status_code == 200, f"Item deletion failed: {delete_resp.text}"
    delete_msg = delete_resp.json().get("message")
    assert delete_msg == "Item deleted successfully", f"Unexpected delete message: {delete_msg}"

    # 4. Verify the item is actually deleted
    get_url = f"{BASE_URL}/api/v1/items/{item_id}"
    get_resp = requests.get(get_url, headers=auth_headers, timeout=20)
    assert get_resp.status_code == 404, f"Expected 404 after deletion, got {get_resp.status_code}"
