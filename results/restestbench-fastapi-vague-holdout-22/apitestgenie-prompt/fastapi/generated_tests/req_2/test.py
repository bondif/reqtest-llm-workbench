import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

@pytest.fixture(scope="module")
def user_credentials():
    """Create a unique user and return its credentials."""
    unique_email = f"user_{uuid.uuid4().hex[:8]}@example.com"
    password = "StrongPass123"
    payload = {
        "email": unique_email,
        "password": password,
        "full_name": "Test User"
    }
    resp = requests.post(f"{BASE_URL}/api/v1/users/signup",
                         json=payload,
                         timeout=20)
    resp.raise_for_status()
    return {"email": unique_email, "password": password}

@pytest.fixture(scope="module")
def auth_token(user_credentials):
    """Obtain an OAuth2 access token for the created user."""
    data = {
        "grant_type": "password",
        "username": user_credentials["email"],
        "password": user_credentials["password"],
        "scope": "",
        "client_id": None,
        "client_secret": None
    }
    resp = requests.post(f"{BASE_URL}/api/v1/login/access-token",
                         data=data,
                         timeout=20)
    resp.raise_for_status()
    token = resp.json()["access_token"]
    return token

def test_create_and_retrieve_item(auth_token):
    """Create an item and verify that retrieving it returns identical data."""
    headers = {"Authorization": f"Bearer {auth_token}"}

    # 1. Create the item
    item_payload = {
        "title": f"Test Item {uuid.uuid4().hex[:6]}",
        "description": "This is a test item."
    }
    create_resp = requests.post(f"{BASE_URL}/api/v1/items/",
                                json=item_payload,
                                headers=headers,
                                timeout=20)
    assert create_resp.status_code == 200, f"Create failed: {create_resp.text}"
    created_item = create_resp.json()
    assert "id" in created_item, "Response missing 'id'"
    assert created_item["title"] == item_payload["title"]
    assert created_item["description"] == item_payload["description"]

    item_id = created_item["id"]

    # 2. Retrieve the same item
    get_resp = requests.get(f"{BASE_URL}/api/v1/items/{item_id}",
                            headers=headers,
                            timeout=20)
    assert get_resp.status_code == 200, f"Get failed: {get_resp.text}"
    retrieved_item = get_resp.json()

    # 3. Verify that the retrieved data matches the created data
    assert retrieved_item["id"] == item_id
    assert retrieved_item["title"] == item_payload["title"]
    assert retrieved_item["description"] == item_payload["description"]
    # Owner ID should be present but we don't assert its value here
