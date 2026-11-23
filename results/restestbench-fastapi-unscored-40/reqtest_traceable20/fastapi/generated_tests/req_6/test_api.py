import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_superuser_item_update():
    """
    Test that a superuser can create an item and then update its title and description.
    The update operation must return HTTP 200 and the response body must contain the
    updated title and description, as well as the original item's id and owner_id.
    """
    # Authenticate as superuser
    token_url = f"{BASE_URL}/api/v1/login/access-token"
    token_payload = {"username": "admin@example.com", "password": "password123"}
    token_response = requests.post(token_url, data=token_payload, timeout=TIMEOUT)
    assert token_response.status_code == 200, f"Token request failed: {token_response.text}"
    token_json = token_response.json()
    assert "access_token" in token_json, "Token response missing 'access_token'"
    access_token = token_json["access_token"]
    auth_headers = {"Authorization": f"Bearer {access_token}", "Content-Type": "application/json"}

    # Create a new item with unique test data
    create_url = f"{BASE_URL}/api/v1/items/"
    title = f"test-title-{uuid.uuid4().hex}"
    description = f"test-description-{uuid.uuid4().hex}"
    create_payload = {"title": title, "description": description}
    create_response = requests.post(create_url, json=create_payload, headers=auth_headers, timeout=TIMEOUT)
    assert create_response.status_code == 200, f"Item creation failed: {create_response.text}"
    create_json = create_response.json()
    # Verify that the created item contains the expected fields
    assert create_json.get("title") == title, "Created item title mismatch"
    assert create_json.get("description") == description, "Created item description mismatch"
    item_id = create_json.get("id")
    owner_id = create_json.get("owner_id")
    assert item_id is not None, "Created item missing 'id'"
    assert owner_id is not None, "Created item missing 'owner_id'"

    # Update the item's title and description
    update_url = f"{BASE_URL}/api/v1/items/{item_id}"
    new_title = f"updated-title-{uuid.uuid4().hex}"
    new_description = f"updated-description-{uuid.uuid4().hex}"
    update_payload = {"title": new_title, "description": new_description}
    update_response = requests.put(update_url, json=update_payload, headers=auth_headers, timeout=TIMEOUT)
    assert update_response.status_code == 200, f"Item update failed: {update_response.text}"
    update_json = update_response.json()
    # Verify that the updated item contains the updated fields and unchanged id/owner_id
    assert update_json.get("title") == new_title, "Updated item title mismatch"
    assert update_json.get("description") == new_description, "Updated item description mismatch"
    assert update_json.get("id") == item_id, "Updated item id changed"
    assert update_json.get("owner_id") == owner_id, "Updated item owner_id changed"
    # No other assertions are made to avoid testing undocumented behavior.
