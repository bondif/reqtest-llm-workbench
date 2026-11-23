import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds per request


def register_user(email: str, password: str) -> dict:
    """Register a new user via the public signup endpoint."""
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {"email": email, "password": password}
    resp = requests.post(url, json=payload, timeout=TIMEOUT)
    resp.raise_for_status()
    return resp.json()


def get_token(email: str, password: str) -> str:
    """
    Obtain an OAuth2 access token using the password flow.
    The exact form field names for the password grant are not specified in the
    OpenAPI spec; we assume the common names 'username' and 'password'.
    """
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {"username": email, "password": password}
    resp = requests.post(url, data=data, timeout=TIMEOUT)
    resp.raise_for_status()
    token_data = resp.json()
    return token_data["access_token"]


def create_item(token: str, title: str, description: str = None) -> dict:
    """Create an item using the authenticated POST endpoint."""
    url = f"{BASE_URL}/api/v1/items/"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    resp = requests.post(url, json=payload, headers=headers, timeout=TIMEOUT)
    resp.raise_for_status()
    return resp.json()


def get_items(token: str) -> dict:
    """Retrieve all items via the authenticated GET endpoint."""
    url = f"{BASE_URL}/api/v1/items/"
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(url, headers=headers, timeout=TIMEOUT)
    resp.raise_for_status()
    return resp.json()


@pytest.mark.timeout(TIMEOUT)
def test_create_and_fetch_items():
    # Unique test data
    user_email = f"testuser-{uuid.uuid4()}@example.com"
    user_password = "password123"

    # Register a new user
    signup_resp = register_user(user_email, user_password)
    assert "email" in signup_resp
    assert signup_resp["email"] == user_email

    # Obtain an access token
    token = get_token(user_email, user_password)
    assert token, "Token should not be empty"

    # Create two distinct items
    title1 = f"test-item-{uuid.uuid4()}"
    title2 = f"test-item-{uuid.uuid4()}"
    item1 = create_item(token, title1, description="First test item")
    item2 = create_item(token, title2, description="Second test item")

    # Verify creation responses contain required fields
    for item in (item1, item2):
        assert "id" in item, "Created item should include an 'id'"
        assert "title" in item, "Created item should include a 'title'"
        assert "owner_id" in item, "Created item should include an 'owner_id'"

    # Fetch all items
    items_resp = get_items(token)
    assert "data" in items_resp, "Response should contain 'data' key"
    assert "count" in items_resp, "Response should contain 'count' key"
    assert isinstance(items_resp["data"], list), "'data' should be a list"

    # Ensure at least two items exist
    assert items_resp["count"] >= 2, "There should be at least two items"

    # Find the created items in the list
    fetched_ids = {item["id"] for item in items_resp["data"]}
    assert item1["id"] in fetched_ids, "First created item not found in fetched list"
    assert item2["id"] in fetched_ids, "Second created item not found in fetched list"

    # Verify titles match
    fetched_items_by_id = {item["id"]: item for item in items_resp["data"]}
    assert fetched_items_by_id[item1["id"]]["title"] == title1, "Title mismatch for first item"
    assert fetched_items_by_id[item2["id"]]["title"] == title2, "Title mismatch for second item"
