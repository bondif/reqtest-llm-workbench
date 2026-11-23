import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def create_user(email: str, password: str, full_name: str = None):
    """Create a new user via the public signup endpoint."""
    payload = {"email": email, "password": password}
    if full_name:
        payload["full_name"] = full_name
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=payload,
        timeout=TIMEOUT,
    )
    resp.raise_for_status()
    return resp.json()  # UserPublic


def get_token(username: str, password: str):
    """Obtain an OAuth2 access token."""
    data = {
        "grant_type": "password",
        "username": username,
        "password": password,
    }
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=data,
        timeout=TIMEOUT,
    )
    resp.raise_for_status()
    return resp.json()["access_token"]


def create_item(token: str, title: str, description: str = None):
    """Create a new item."""
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    resp = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json=payload,
        headers=headers,
        timeout=TIMEOUT,
    )
    return resp


def get_item(token: str, item_id: str):
    """Retrieve an item by ID."""
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(
        f"{BASE_URL}/api/v1/items/{item_id}",
        headers=headers,
        timeout=TIMEOUT,
    )
    return resp


@pytest.mark.parametrize(
    "description",
    [
        None,
        "A simple test item description",
    ],
)
def test_create_and_retrieve_item(description):
    """
    Test that an item can be created and subsequently retrieved,
    and that the retrieved item matches the created one.
    """
    # Generate unique test data
    test_email = f"{uuid.uuid4()}@example.com"
    test_password = "Password123!"
    test_title = f"Test Item {uuid.uuid4()}"
    # Create user
    user = create_user(test_email, test_password)
    assert "id" in user, "User creation response missing 'id'"
    user_id = user["id"]
    # Obtain token
    token = get_token(test_email, test_password)
    assert token, "Token response missing access token"

    # Create item
    create_resp = create_item(token, test_title, description)
    assert create_resp.status_code == 200, f"Unexpected status code {create_resp.status_code} on item creation"
    item = create_resp.json()
    # Assertions for created item
    assert "id" in item, "Created item response missing 'id'"
    assert "title" in item, "Created item response missing 'title'"
    assert "owner_id" in item, "Created item response missing 'owner_id'"
    assert item["title"] == test_title, "Item title does not match"
    assert item.get("description") == description, "Item description does not match"
    assert item["owner_id"] == user_id, "Item owner_id does not match user id"

    item_id = item["id"]

    # Retrieve item
    get_resp = get_item(token, item_id)
    assert get_resp.status_code == 200, f"Unexpected status code {get_resp.status_code} on item retrieval"
    retrieved_item = get_resp.json()
    # Assertions for retrieved item
    assert retrieved_item["id"] == item_id, "Retrieved item id does not match created id"
    assert retrieved_item["title"] == test_title, "Retrieved item title does not match"
    assert retrieved_item.get("description") == description, "Retrieved item description does not match"
    assert retrieved_item["owner_id"] == user_id, "Retrieved item owner_id does not match user id"
    # Ensure no unexpected fields are present
    expected_keys = {"id", "title", "description", "owner_id"}
    assert set(retrieved_item.keys()).issubset(expected_keys), "Unexpected fields in retrieved item"

    # Note: The test does not delete the created user or item; cleanup is optional.
