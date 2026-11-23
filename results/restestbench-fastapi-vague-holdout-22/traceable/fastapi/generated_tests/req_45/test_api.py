import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds per request

def get_auth_header(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture(scope="session")
def admin_token() -> str:
    """
    Obtain an access token for the admin user.
    """
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
    }
    resp = requests.post(login_url, data=data, timeout=TIMEOUT)
    assert resp.status_code == 200, f"Admin login failed: {resp.status_code} {resp.text}"
    token_data = resp.json()
    assert "access_token" in token_data, "Token not found in login response"
    return token_data["access_token"]

@pytest.fixture
def new_user(admin_token) -> dict:
    """
    Create a new non-admin user with a unique email.
    """
    create_user_url = f"{BASE_URL}/api/v1/users/"
    user_email = f"{uuid.uuid4()}@example.com"
    payload = {
        "email": user_email,
        "password": "TestPass123",
        "full_name": "Test User",
    }
    resp = requests.post(
        create_user_url,
        json=payload,
        headers=get_auth_header(admin_token),
        timeout=TIMEOUT,
    )
    assert resp.status_code == 200, f"User creation failed: {resp.status_code} {resp.text}"
    user = resp.json()
    assert "id" in user, "User ID missing in creation response"
    return user

@pytest.fixture
def new_item(admin_token, new_user) -> dict:
    """
    Create a new item owned by the newly created user.
    """
    create_item_url = f"{BASE_URL}/api/v1/items/"
    item_title = f"Test Item {uuid.uuid4()}"
    payload = {
        "title": item_title,
        "description": "A test item for deletion verification.",
    }
    resp = requests.post(
        create_item_url,
        json=payload,
        headers=get_auth_header(admin_token),
        timeout=TIMEOUT,
    )
    assert resp.status_code == 200, f"Item creation failed: {resp.status_code} {resp.text}"
    item = resp.json()
    assert "id" in item, "Item ID missing in creation response"
    assert item.get("owner_id") == new_user["id"], "Item owner_id does not match user ID"
    return item

def test_admin_deletes_user_and_their_items(admin_token, new_user, new_item):
    """
    Verify that deleting a user as admin also deletes all items owned by that user.
    """
    user_id = new_user["id"]
    item_id = new_item["id"]

    # Delete the user
    delete_user_url = f"{BASE_URL}/api/v1/users/{user_id}"
    resp = requests.delete(
        delete_user_url,
        headers=get_auth_header(admin_token),
        timeout=TIMEOUT,
    )
    assert resp.status_code == 200, f"User deletion failed: {resp.status_code} {resp.text}"
    # The response should contain a message
    assert "message" in resp.json(), "Deletion response missing message"

    # Verify the user no longer exists
    get_user_url = f"{BASE_URL}/api/v1/users/{user_id}"
    resp = requests.get(
        get_user_url,
        headers=get_auth_header(admin_token),
        timeout=TIMEOUT,
    )
    assert resp.status_code == 404, f"Deleted user still accessible: {resp.status_code} {resp.text}"

    # Verify the item no longer exists
    get_item_url = f"{BASE_URL}/api/v1/items/{item_id}"
    resp = requests.get(
        get_item_url,
        headers=get_auth_header(admin_token),
        timeout=TIMEOUT,
    )
    assert resp.status_code == 404, f"Item of deleted user still accessible: {resp.status_code} {resp.text}"
    # If the service returns a different error code, the test will fail, indicating a defect
    # in cascading deletion logic.
