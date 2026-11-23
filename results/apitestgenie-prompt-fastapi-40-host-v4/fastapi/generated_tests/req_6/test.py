import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
SUPERUSER_CREDENTIALS = {
    "username": "admin@example.com",
    "password": "password123",
}

def get_superuser_token():
    """Authenticate as superuser and return the access token."""
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "grant_type": "password",
        "username": SUPERUSER_CREDENTIALS["username"],
        "password": SUPERUSER_CREDENTIALS["password"],
    }
    response = requests.post(login_url, data=payload, timeout=20)
    assert response.status_code == 200, f"Login failed: {response.text}"
    token = response.json().get("access_token")
    assert token, "No access_token returned"
    return token

@pytest.mark.parametrize(
    "initial_item, updated_item",
    [
        (
            {"title": "Test Item", "description": "Initial description"},
            {"title": "Updated Title", "description": "Updated description"},
        )
    ],
)
def test_superuser_item_update(initial_item, updated_item):
    token = get_superuser_token()
    headers = {"Authorization": f"Bearer {token}"}

    # Create a new item
    create_url = f"{BASE_URL}/api/v1/items/"
    create_resp = requests.post(create_url, json=initial_item, headers=headers, timeout=20)
    assert create_resp.status_code == 200, f"Item creation failed: {create_resp.text}"
    created = create_resp.json()
    assert "id" in created and "owner_id" in created, "Missing id or owner_id in creation response"

    item_id = created["id"]
    owner_id = created["owner_id"]

    # Update the item
    update_url = f"{BASE_URL}/api/v1/items/{item_id}"
    update_resp = requests.put(update_url, json=updated_item, headers=headers, timeout=20)
    assert update_resp.status_code == 200, f"Item update failed: {update_resp.text}"
    updated = update_resp.json()

    # Verify updated fields
    assert updated.get("title") == updated_item["title"], "Title did not update correctly"
    assert updated.get("description") == updated_item["description"], "Description did not update correctly"

    # Verify id and owner_id remain unchanged
    assert updated.get("id") == item_id, "Item ID changed after update"
    assert updated.get("owner_id") == owner_id, "Owner ID changed after update"
