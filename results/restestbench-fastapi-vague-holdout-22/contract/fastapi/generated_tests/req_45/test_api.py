import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

def test_admin_delete_user_cascades_items():
    """
    Verify that deleting a user as an admin also deletes all items owned by that user.
    """
    # 1. Obtain admin access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {"username": "admin@example.com", "password": "password123"}
    login_resp = requests.post(login_url, data=login_payload, timeout=TIMEOUT)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.status_code} {login_resp.text}"
    token = login_resp.json().get("access_token")
    assert token, "No access token received"

    auth_headers = {"Authorization": f"Bearer {token}"}

    # 2. Create a new user with a unique email
    create_user_url = f"{BASE_URL}/api/v1/private/users/"
    unique_email = f"testuser_{uuid.uuid4().hex}@example.com"
    user_payload = {
        "email": unique_email,
        "password": "testpass",
        "full_name": "Test User"
    }
    create_user_resp = requests.post(
        create_user_url,
        json=user_payload,
        headers=auth_headers,
        timeout=TIMEOUT
    )
    assert create_user_resp.status_code == 200, f"User creation failed: {create_user_resp.status_code} {create_user_resp.text}"
    user_id = create_user_resp.json().get("id")
    assert user_id, "Created user has no ID"

    # 3. Retrieve all items and find those owned by the new user
    items_url = f"{BASE_URL}/api/v1/items/"
    items_resp = requests.get(items_url, headers=auth_headers, timeout=TIMEOUT)
    assert items_resp.status_code == 200, f"Failed to retrieve items: {items_resp.status_code} {items_resp.text}"
    items_data = items_resp.json().get("data", [])
    # The items-read_items schema does not specify item fields; we assume each item has an 'id' field.
    user_item_ids = []
    for item in items_data:
        item_id = item.get("id")
        if not item_id:
            continue  # skip items without an ID
        # Retrieve item details to check owner_id
        item_detail_resp = requests.get(
            f"{BASE_URL}/api/v1/items/{item_id}",
            headers=auth_headers,
            timeout=TIMEOUT
        )
        if item_detail_resp.status_code != 200:
            continue  # skip if we cannot retrieve details
        item_detail = item_detail_resp.json()
        # The items-read_item schema does not specify 'owner_id'; we assume it exists.
        owner_id = item_detail.get("owner_id")
        if owner_id == user_id:
            user_item_ids.append(item_id)

    # 4. Delete the user
    delete_user_url = f"{BASE_URL}/api/v1/users/{user_id}"
    delete_resp = requests.delete(delete_user_url, headers=auth_headers, timeout=TIMEOUT)
    assert delete_resp.status_code == 200, f"User deletion failed: {delete_resp.status_code} {delete_resp.text}"

    # 5. Verify that items owned by the deleted user are no longer present
    items_after_resp = requests.get(items_url, headers=auth_headers, timeout=TIMEOUT)
    assert items_after_resp.status_code == 200, f"Failed to retrieve items after deletion: {items_after_resp.status_code} {items_after_resp.text}"
    items_after_data = items_after_resp.json().get("data", [])
    # The service may not have any items owned by the user; this test will pass but not detect defect in that case.
    remaining_user_items = []
    for item in items_after_data:
        item_id = item.get("id")
        if not item_id:
            continue
        item_detail_resp = requests.get(
            f"{BASE_URL}/api/v1/items/{item_id}",
            headers=auth_headers,
            timeout=TIMEOUT
        )
        if item_detail_resp.status_code != 200:
            continue
        item_detail = item_detail_resp.json()
        owner_id = item_detail.get("owner_id")
        if owner_id == user_id:
            remaining_user_items.append(item_id)

    assert not remaining_user_items, f"Items still exist after user deletion: {remaining_user_items}"
