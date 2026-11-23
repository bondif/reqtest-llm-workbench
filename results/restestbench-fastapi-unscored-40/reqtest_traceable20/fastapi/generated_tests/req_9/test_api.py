import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def get_superuser_token() -> str:
    """Authenticate as superuser and return access token."""
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
    }
    resp = requests.post(login_url, data=data, timeout=20)
    assert resp.status_code == 200, f"Login failed: {resp.status_code} {resp.text}"
    token_data = resp.json()
    assert "access_token" in token_data, "Login response missing access_token"
    return token_data["access_token"]

def test_create_and_delete_item():
    """Test creating an item and then deleting it as a superuser."""
    token = get_superuser_token()
    auth_headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }

    # Create a new item with unique title
    create_url = f"{BASE_URL}/api/v1/items/"
    title = f"test-item-{uuid.uuid4()}"
    payload = {"title": title, "description": "Test description"}
    create_resp = requests.post(create_url, json=payload, headers=auth_headers, timeout=20)
    assert create_resp.status_code == 200, f"Item creation failed: {create_resp.status_code} {create_resp.text}"
    created_item = create_resp.json()
    assert "id" in created_item, "Created item response missing 'id'"
    item_id = created_item["id"]

    # Delete the created item
    delete_url = f"{BASE_URL}/api/v1/items/{item_id}"
    delete_resp = requests.delete(delete_url, headers=auth_headers, timeout=20)
    assert delete_resp.status_code == 200, f"Item deletion failed: {delete_resp.status_code} {delete_resp.text}"
    delete_json = delete_resp.json()
    assert delete_json.get("message") == "Item deleted successfully", (
        f"Unexpected delete message: {delete_json}"
    )

    # Verify the item is no longer retrievable
    get_url = f"{BASE_URL}/api/v1/items/{item_id}"
    get_resp = requests.get(get_url, headers=auth_headers, timeout=20)
    assert get_resp.status_code == 404, f"Expected 404 after deletion, got {get_resp.status_code}"
