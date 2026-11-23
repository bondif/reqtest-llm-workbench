import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20

def get_token(email: str, password: str) -> str:
    """Helper to obtain an OAuth2 access token."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "grant_type": "password",
        "username": email,
        "password": password,
        "scope": "",
    }
    resp = requests.post(url, data=payload, timeout=TIMEOUT)
    resp.raise_for_status()
    return resp.json()["access_token"]

def test_user_item_lifecycle_and_superuser_access():
    # 1. Register a unique user
    unique_email = f"test_{uuid.uuid4().hex[:8]}@example.com"
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": unique_email,
        "password": "StrongPass123",
        "full_name": "Test User",
    }
    signup_resp = requests.post(signup_url, json=signup_payload, timeout=TIMEOUT)
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    user_id = signup_resp.json()["id"]

    # 2. Authenticate the user
    user_token = get_token(unique_email, "StrongPass123")
    auth_headers = {"Authorization": f"Bearer {user_token}"}

    # 3. Create an item
    create_item_url = f"{BASE_URL}/api/v1/items/"
    item_payload = {"title": "Test Item", "description": "A test item"}
    item_resp = requests.post(create_item_url, json=item_payload, headers=auth_headers, timeout=TIMEOUT)
    assert item_resp.status_code == 200, f"Item creation failed: {item_resp.text}"
    item_id = item_resp.json()["id"]

    # 4. Delete the user's own account
    delete_user_url = f"{BASE_URL}/api/v1/users/me"
    delete_resp = requests.delete(delete_user_url, headers=auth_headers, timeout=TIMEOUT)
    assert delete_resp.status_code == 200, f"User deletion failed: {delete_resp.text}"
    assert delete_resp.json().get("message") == "User deleted successfully", "Unexpected deletion message"

    # 5. Authenticate as superuser
    super_token = get_token("admin@example.com", "password123")
    super_headers = {"Authorization": f"Bearer {super_token}"}

    # 6. Attempt to retrieve the deleted user's item
    get_item_url = f"{BASE_URL}/api/v1/items/{item_id}"
    get_resp = requests.get(get_item_url, headers=super_headers, timeout=TIMEOUT)
    assert get_resp.status_code == 404, f"Expected 404, got {get_resp.status_code}"
    assert get_resp.json().get("detail") == "Item not found", "Unexpected error detail"
