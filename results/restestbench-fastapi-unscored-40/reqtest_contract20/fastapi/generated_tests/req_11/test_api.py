import pytest
import requests
import uuid

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def register_user(email: str, password: str, full_name: str = None) -> dict:
    """Register a new user via the documented /api/v1/users/signup endpoint."""
    payload = {"email": email, "password": password}
    if full_name is not None:
        payload["full_name"] = full_name
    response = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=payload,
        timeout=TIMEOUT,
    )
    response.raise_for_status()
    return response.json()


def get_token(username: str, password: str) -> str:
    """Obtain an OAuth2 access token via the documented /api/v1/login/access-token endpoint."""
    data = {"username": username, "password": password}
    response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=data,
        timeout=TIMEOUT,
    )
    response.raise_for_status()
    return response.json()["access_token"]


@pytest.mark.skip(reason="Create item endpoint is not defined in the OpenAPI spec; cannot perform the test.")
def test_delete_item_insufficient_permissions():
    """
    This test is intentionally skipped because the OpenAPI specification does not provide an endpoint
    for creating items, which is required by the requirement. Without a way to create an item,
    we cannot obtain a valid item ID to test the delete operation with insufficient permissions.
    """
    # The following code is left as a placeholder to illustrate the intended test flow
    # if a create-item endpoint were available.

    # # Register first user and obtain token
    # user1_email = f"user1_{uuid.uuid4().hex[:8]}@example.com"
    # user1_password = "password123"
    # register_user(user1_email, user1_password)
    # token1 = get_token(user1_email, user1_password)

    # # Create an item (hypothetical endpoint)
    # item_id = uuid.uuid4()
    # create_response = requests.post(
    #     f"{BASE_URL}/api/v1/items",
    #     json={"name": "Test Item", "description": "A test item"},
    #     headers={"Authorization": f"Bearer {token1}"},
    #     timeout=TIMEOUT,
    # )
    # create_response.raise_for_status()
    # item_id = create_response.json()["id"]

    # # Register second user and obtain token
    # user2_email = f"user2_{uuid.uuid4().hex[:8]}@example.com"
    # user2_password = "password456"
    # register_user(user2_email, user2_password)
    # token2 = get_token(user2_email, user2_password)

    # # Attempt to delete the item with the second user's token
    # delete_response = requests.delete(
    #     f"{BASE_URL}/api/v1/items/{item_id}",
    #     headers={"Authorization": f"Bearer {token2}"},
    #     timeout=TIMEOUT,
    # )
    # assert delete_response.status_code == 400
    # assert delete_response.json()["detail"] == "Not enough permissions"
