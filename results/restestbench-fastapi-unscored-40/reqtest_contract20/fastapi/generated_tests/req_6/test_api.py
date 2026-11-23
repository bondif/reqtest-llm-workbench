import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_superuser_create_and_update_item():
    # Authenticate as superuser
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    login_resp = requests.post(login_url, data=login_data, timeout=20)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.status_code} {login_resp.text}"
    login_json = login_resp.json()
    assert "access_token" in login_json, "Login response missing access_token"
    access_token = login_json["access_token"]

    # Create a new item
    create_url = f"{BASE_URL}/api/v1/items/"
    unique_title = f"test-item-{uuid.uuid4()}"
    create_payload = {
        "title": unique_title
        # description is optional; omitted here
    }
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    create_resp = requests.post(create_url, json=create_payload, headers=headers, timeout=20)
    assert create_resp.status_code == 200, f"Create item failed: {create_resp.status_code} {create_resp.text}"
    create_json = create_resp.json()
    assert "id" in create_json, "Create response missing id"
    assert "owner_id" in create_json, "Create response missing owner_id"
    item_id = create_json["id"]
    owner_id = create_json["owner_id"]

    # Update the item's title and description
    update_url = f"{BASE_URL}/api/v1/items/{item_id}"
    updated_title = f"updated-{uuid.uuid4()}"
    updated_description = "Updated description"
    update_payload = {
        "title": updated_title,
        "description": updated_description
    }
    update_resp = requests.put(update_url, json=update_payload, headers=headers, timeout=20)

    # Requirement: verify update returns HTTP 200
    assert update_resp.status_code == 200, f"Update item failed: {update_resp.status_code} {update_resp.text}"
    update_json = update_resp.json()

    # Verify response body contains updated title and description matching input
    assert update_json.get("title") == updated_title, "Updated title does not match"
    assert update_json.get("description") == updated_description, "Updated description does not match"

    # Verify id and owner_id match original item
    assert update_json.get("id") == item_id, "Item id mismatch after update"
    assert update_json.get("owner_id") == owner_id, "Owner id mismatch after update"
