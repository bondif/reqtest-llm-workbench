import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def register_user(email: str, password: str, full_name: str = "Test User") -> dict:
    """Register a new user via the signup endpoint."""
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {"email": email, "password": password, "full_name": full_name}
    response = requests.post(url, json=payload, timeout=TIMEOUT)
    response.raise_for_status()
    return response.json()


def get_token(email: str, password: str) -> str:
    """Obtain an access token for a user."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "grant_type": "password",
        "username": email,
        "password": password,
    }
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    response = requests.post(url, data=data, headers=headers, timeout=TIMEOUT)
    response.raise_for_status()
    token = response.json().get("access_token")
    assert token is not None, "Token not found in response"
    return token


def create_item(token: str, title: str, description: str = None) -> dict:
    """Create a new item."""
    url = f"{BASE_URL}/api/v1/items/"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    response = requests.post(url, json=payload, headers=headers, timeout=TIMEOUT)
    response.raise_for_status()
    return response.json()


def delete_item(token: str, item_id: str) -> requests.Response:
    """Attempt to delete an item."""
    url = f"{BASE_URL}/api/v1/items/{item_id}"
    headers = {"Authorization": f"Bearer {token}"}
    return requests.delete(url, headers=headers, timeout=TIMEOUT)


@pytest.mark.parametrize("user_role", ["first", "second"])
def test_delete_item_by_non_owner(user_role):
    """
    Test that a normal user cannot delete an item owned by another user.
    The test registers two users, creates an item with the first user,
    and attempts to delete it with the second user's token.
    It verifies that the response status code is 400 and the detail
    message is 'Not enough permissions'.
    """
    # Generate unique credentials for both users
    email1 = f"first_{uuid.uuid4().hex[:8]}@example.com"
    password1 = "Password123!"
    email2 = f"second_{uuid.uuid4().hex[:8]}@example.com"
    password2 = "Password456!"

    # Register first user
    user1 = register_user(email1, password1)
    assert "id" in user1, "User ID missing in signup response"

    # Obtain token for first user
    token1 = get_token(email1, password1)
    assert isinstance(token1, str) and token1, "Invalid token for first user"

    # Create an item with first user
    item = create_item(token1, title="Test Item", description="A test item")
    assert "id" in item, "Item ID missing in creation response"
    assert "owner_id" in item, "Owner ID missing in item response"
    item_id = item["id"]

    # Register second user
    user2 = register_user(email2, password2)
    assert "id" in user2, "User ID missing in signup response for second user"

    # Obtain token for second user
    token2 = get_token(email2, password2)
    assert isinstance(token2, str) and token2, "Invalid token for second user"

    # Attempt to delete the item with second user's token
    delete_response = delete_item(token2, item_id)

    # Assert that the response status code is 400 as per requirement
    assert delete_response.status_code == 400, (
        f"Expected status code 400, got {delete_response.status_code}"
    )

    # Assert that the response body contains the expected detail message
    try:
        delete_json = delete_response.json()
    except ValueError:
        pytest.fail("Delete response is not valid JSON")

    assert (
        delete_json.get("detail") == "Not enough permissions"
    ), f"Expected detail 'Not enough permissions', got {delete_json.get('detail')}"
