import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
SUPERUSER_CREDENTIALS = {
    "username": "admin@example.com",
    "password": "password123",
    "grant_type": "password",
}

def get_superuser_token():
    """Obtain an OAuth2 access token for the superuser."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    response = requests.post(url, data=SUPERUSER_CREDENTIALS, timeout=20)
    assert response.status_code == 200, f"Login failed: {response.text}"
    token_data = response.json()
    assert "access_token" in token_data, "Token not found in response"
    return token_data["access_token"]

@pytest.mark.parametrize("item_payload", [
    {"title": "Test Item", "description": "A test item for deletion"},
])
def test_superuser_create_and_delete_item(item_payload):
    # 1. Authenticate as superuser
    token = get_superuser_token()
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Create an item
    create_url = f"{BASE_URL}/api/v1/items/"
    create_resp = requests.post(create_url, json=item_payload, headers=headers, timeout=20)
    assert create_resp.status_code == 200, f"Item creation failed: {create_resp.text}"
    item = create_resp.json()
    assert "id" in item, "Created item response missing 'id'"
    item_id = item["id"]

    # 3. Delete the created item
    delete_url = f"{BASE_URL}/api/v1/items/{item_id}"
    delete_resp = requests.delete(delete_url, headers=headers, timeout=20)
    assert delete_resp.status_code == 200, f"Item deletion failed: {delete_resp.text}"
    delete_msg = delete_resp.json()
    assert delete_msg.get("message") == "Item deleted successfully", (
        f"Unexpected deletion message: {delete_msg}"
    )

    # 4. Confirm the item is deleted (GET should return 404)
    get_url = f"{BASE_URL}/api/v1/items/{item_id}"
    get_resp = requests.get(get_url, headers=headers, timeout=20)
    assert get_resp.status_code == 404, (
        f"Expected 404 after deletion, got {get_resp.status_code}: {get_resp.text}"
    )
