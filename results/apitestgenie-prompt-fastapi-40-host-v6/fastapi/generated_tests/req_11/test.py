import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def register_user(email: str, password: str = "Password123!", full_name: str = "Test User"):
    """Register a new user and return the user data."""
    payload = {"email": email, "password": password, "full_name": full_name}
    resp = requests.post(f"{BASE_URL}/api/v1/users/signup", json=payload, timeout=20)
    resp.raise_for_status()
    return resp.json()

def get_token(username: str, password: str = "Password123!"):
    """Obtain an OAuth2 access token for the given credentials."""
    data = {
        "grant_type": "password",
        "username": username,
        "password": password,
        "scope": "",
        "client_id": None,
        "client_secret": None,
    }
    resp = requests.post(f"{BASE_URL}/api/v1/login/access-token", data=data, timeout=20)
    resp.raise_for_status()
    return resp.json()["access_token"]

def create_item(token: str, title: str = "Test Item", description: str = "Test description"):
    """Create an item as the authenticated user."""
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title, "description": description}
    resp = requests.post(f"{BASE_URL}/api/v1/items/", json=payload, headers=headers, timeout=20)
    resp.raise_for_status()
    return resp.json()  # contains id, owner_id, etc.

@pytest.mark.parametrize("first_user_email, second_user_email", [
    (f"user_{uuid.uuid4().hex[:8]}@example.com",
     f"user_{uuid.uuid4().hex[:8]}@example.com")
])
def test_user_cannot_delete_others_item(first_user_email, second_user_email):
    # Register first user and obtain token
    register_user(first_user_email)
    token_first = get_token(first_user_email)

    # Create an item with the first user
    item = create_item(token_first)
    item_id = item["id"]

    # Register second user and obtain token
    register_user(second_user_email)
    token_second = get_token(second_user_email)

    # Attempt to delete the item with the second user's token
    headers_second = {"Authorization": f"Bearer {token_second}"}
    delete_resp = requests.delete(
        f"{BASE_URL}/api/v1/items/{item_id}",
        headers=headers_second,
        timeout=20
    )

    # Verify the response indicates insufficient permissions
    assert delete_resp.status_code == 400, (
        f"Expected status 400, got {delete_resp.status_code}. "
        f"Response body: {delete_resp.text}"
    )
    json_body = delete_resp.json()
    assert "detail" in json_body, "Response JSON does not contain 'detail' field."
    assert json_body["detail"] == "Not enough permissions", (
        f"Expected detail 'Not enough permissions', got '{json_body['detail']}'."
    )
