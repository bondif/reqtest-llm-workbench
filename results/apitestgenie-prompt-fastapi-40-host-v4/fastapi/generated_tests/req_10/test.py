import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
LOGIN_URL = f"{BASE_URL}/api/v1/login/access-token"
CREATE_USER_URL = f"{BASE_URL}/api/v1/private/users/"
DELETE_ITEM_URL = f"{BASE_URL}/api/v1/items/{{item_id}}"

SUPERUSER_CREDENTIALS = {
    "email": "admin@example.com",
    "password": "password123",
    "full_name": "Admin User",
    "is_superuser": True,
}

@pytest.fixture(scope="session")
def superuser_token():
    """
    Ensure the superuser exists and return a valid access token.
    """
    # Attempt to create the superuser; ignore if already exists
    create_resp = requests.post(
        CREATE_USER_URL,
        json=SUPERUSER_CREDENTIALS,
        timeout=20,
    )
    if create_resp.status_code not in (200, 422):
        create_resp.raise_for_status()

    # Obtain access token
    token_resp = requests.post(
        LOGIN_URL,
        data={
            "grant_type": "password",
            "username": SUPERUSER_CREDENTIALS["email"],
            "password": SUPERUSER_CREDENTIALS["password"],
        },
        timeout=20,
    )
    token_resp.raise_for_status()
    token = token_resp.json()["access_token"]
    return token

def test_delete_nonexistent_item(superuser_token):
    """
    Attempt to delete an item with a random UUID that does not exist.
    Expect a 404 response with detail 'Item not found'.
    """
    nonexistent_id = str(uuid.uuid4())
    headers = {"Authorization": f"Bearer {superuser_token}"}
    resp = requests.delete(
        DELETE_ITEM_URL.format(item_id=nonexistent_id),
        headers=headers,
        timeout=20,
    )
    assert resp.status_code == 404, f"Expected 404, got {resp.status_code}"
    json_body = resp.json()
    assert "detail" in json_body, "Response JSON missing 'detail' field"
    assert json_body["detail"] == "Item not found", (
        f"Expected detail 'Item not found', got {json_body['detail']}"
    )
