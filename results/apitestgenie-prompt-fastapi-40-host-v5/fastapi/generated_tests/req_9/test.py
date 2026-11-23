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
    }
    response = requests.post(login_url, data=payload, timeout=10)
    assert response.status_code == 200, f"Login failed: {response.text}"
    token = response.json().get("access_token")
    assert token, "No access_token returned"
    return token

@pytest.mark.integration
def test_superuser_create_and_delete_item():
    # 1. Authenticate as superuser
    token = get_superuser_token()
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Create an item
    create_url = f"{BASE_URL}/api/v1/items/"
    item_payload = {"title": "Test Item", "description": "Test description"}
    create_resp = requests.post(create_url, json=item_payload, headers=headers, timeout=10)
    assert create_resp.status_code == 200, f"Item creation failed: {create_resp.text}"
    item_data = create_resp.json()
    item_id = item_data.get("id")
    assert item_id, "Created item has no ID"

    # 3. Delete the created item
    delete_url = f"{BASE_URL}/api/v1/items/{item_id}"
    delete_resp = requests.delete(delete_url, headers=headers, timeout=10)
    assert delete_resp.status_code == 200, f"Item deletion failed: {delete_resp.text}"
    delete_msg = delete_resp.json().get("message")
    assert delete_msg == "Item deleted successfully", f"Unexpected delete message: {delete_msg}"

    # 4. Confirm the item is deleted
    get_resp = requests.get(delete_url, headers=headers, timeout=10)
    assert get_resp.status_code == 404, f"Deleted item still retrievable: {get_resp.text}"
