import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def get_superuser_token():
    """Authenticate as superuser and return the access token."""
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
        "scope": "",
    }
    response = requests.post(login_url, data=payload, timeout=20)
    assert response.status_code == 200, f"Login failed: {response.text}"
    token = response.json().get("access_token")
    assert token, "No access_token in login response"
    return token

@pytest.fixture(scope="module")
def superuser_token():
    return get_superuser_token()

def test_superuser_create_and_update_item(superuser_token):
    headers = {"Authorization": f"Bearer {superuser_token}"}

    # 1. Create a new item
    create_url = f"{BASE_URL}/api/v1/items/"
    create_payload = {"title": "Test Item", "description": "Initial description"}
    create_resp = requests.post(create_url, json=create_payload, headers=headers, timeout=20)
    assert create_resp.status_code == 200, f"Item creation failed: {create_resp.text}"
    created_item = create_resp.json()
    assert all(k in created_item for k in ("id", "owner_id", "title", "description")), \
        "Missing fields in created item response"

    item_id = created_item["id"]
    owner_id = created_item["owner_id"]

    # 2. Update the item's title and description
    update_url = f"{BASE_URL}/api/v1/items/{item_id}"
    update_payload = {"title": "Updated Title", "description": "Updated description"}
    update_resp = requests.put(update_url, json=update_payload, headers=headers, timeout=20)
    assert update_resp.status_code == 200, f"Item update failed: {update_resp.text}"
    updated_item = update_resp.json()

    # 3. Verify response contains updated fields and unchanged id/owner_id
    assert updated_item.get("title") == update_payload["title"], "Title not updated correctly"
    assert updated_item.get("description") == update_payload["description"], "Description not updated correctly"
    assert updated_item.get("id") == item_id, "Item ID changed after update"
    assert updated_item.get("owner_id") == owner_id, "Owner ID changed after update"
