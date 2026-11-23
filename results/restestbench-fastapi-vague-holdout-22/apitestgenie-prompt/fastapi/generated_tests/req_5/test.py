import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_create_and_fetch_items():
    # 1. Register a new user
    signup_payload = {
        "email": f"test_{uuid.uuid4().hex[:8]}@example.com",
        "password": "StrongPass123",
        "full_name": "Test User"
    }
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=signup_payload,
        timeout=20
    )
    assert resp.status_code == 200, f"Signup failed: {resp.text}"
    user = resp.json()
    assert "id" in user, "User ID missing in signup response"

    # 2. Obtain an access token
    login_payload = {
        "username": signup_payload["email"],
        "password": signup_payload["password"]
    }
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload,
        timeout=20
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    token = resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 3. Create two unique items
    item_titles = [
        f"Test Item {uuid.uuid4().hex[:6]}",
        f"Test Item {uuid.uuid4().hex[:6]}"
    ]
    created_ids = []
    for title in item_titles:
        item_payload = {"title": title, "description": "Test description"}
        resp = requests.post(
            f"{BASE_URL}/api/v1/items/",
            json=item_payload,
            headers=headers,
            timeout=20
        )
        assert resp.status_code == 200, f"Item creation failed: {resp.text}"
        item = resp.json()
        assert item["title"] == title, "Returned title mismatch"
        created_ids.append(item["id"])

    # 4. Retrieve all items
    resp = requests.get(
        f"{BASE_URL}/api/v1/items/",
        headers=headers,
        timeout=20
    )
    assert resp.status_code == 200, f"Fetching items failed: {resp.text}"
    items_response = resp.json()
    items = items_response["data"]
    returned_titles = {item["title"] for item in items}

    # 5. Verify both created items are present
    for title in item_titles:
        assert title in returned_titles, f"Missing created item: {title}"

    # 6. Optional sanity check on count
    assert items_response["count"] >= 2, "Item count less than expected"
