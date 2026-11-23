import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds per request


def get_token(email: str, password: str) -> str:
    """Obtain an OAuth2 access token for the given credentials."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "grant_type": "password",
        "username": email,
        "password": password,
    }
    resp = requests.post(url, data=data, timeout=TIMEOUT)
    resp.raise_for_status()
    return resp.json()["access_token"]


def create_user(email: str, password: str, full_name: str = None) -> dict:
    """Register a new user."""
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {"email": email, "password": password}
    if full_name:
        payload["full_name"] = full_name
    resp = requests.post(url, json=payload, timeout=TIMEOUT)
    resp.raise_for_status()
    return resp.json()


def create_item(token: str, title: str, description: str = None) -> dict:
    """Create an item as the authenticated user."""
    url = f"{BASE_URL}/api/v1/items/"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    resp = requests.post(url, json=payload, headers=headers, timeout=TIMEOUT)
    resp.raise_for_status()
    return resp.json()


def delete_user_me(token: str) -> dict:
    """Delete the authenticated user's own account."""
    url = f"{BASE_URL}/api/v1/users/me"
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.delete(url, headers=headers, timeout=TIMEOUT)
    resp.raise_for_status()
    return resp.json()


def get_item(token: str, item_id: str) -> requests.Response:
    """Retrieve an item by ID."""
    url = f"{BASE_URL}/api/v1/items/{item_id}"
    headers = {"Authorization": f"Bearer {token}"}
    return requests.get(url, headers=headers, timeout=TIMEOUT)


@pytest.mark.timeout(TIMEOUT)
def test_user_item_deletion_and_superuser_access():
    # 1. Register a new user with unique email
    unique_email = f"testuser_{uuid.uuid4().hex[:8]}@example.com"
    password = "StrongPass123"
    user = create_user(unique_email, password, full_name="Test User")
    assert "id" in user, "User creation response missing 'id'"

    # 2. Authenticate to get a token
    token = get_token(unique_email, password)
    assert token, "Token not returned"

    # 3. Create an item using that token
    item = create_item(token, title="Test Item", description="A test item")
    assert "id" in item, "Item creation response missing 'id'"
    item_id = item["id"]

    # 4. Delete the user's own account
    delete_resp = delete_user_me(token)
    assert delete_resp.get("message") == "User deleted successfully", (
        f"Unexpected delete message: {delete_resp.get('message')}"
    )

    # 5. Login as superuser
    super_token = get_token("admin@example.com", "password123")
    assert super_token, "Superuser token not returned"

    # 6. Attempt to GET the item by ID as superuser
    resp = get_item(super_token, item_id)
    assert resp.status_code == 404, f"Expected 404, got {resp.status_code}"
    # The spec does not define the 404 response schema; we check for a 'detail' field
    json_resp = resp.json()
    assert json_resp.get("detail") == "Item not found", (
        f"Unexpected detail message: {json_resp.get('detail')}"
    )
    # Note: If the service returns a different error message or status code,
    # this test will fail, indicating a defect in the implementation.
