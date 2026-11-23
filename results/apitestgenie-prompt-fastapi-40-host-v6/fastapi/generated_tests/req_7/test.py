import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
LOGIN_URL = f"{BASE_URL}/api/v1/login/access-token"
ITEM_UPDATE_URL = f"{BASE_URL}/api/v1/items/{{item_id}}"

SUPERUSER_CREDENTIALS = {
    "username": "admin@example.com",
    "password": "password123",
    "grant_type": "password",
}

def get_superuser_token():
    """Authenticate as superuser and return the access token."""
    response = requests.post(
        LOGIN_URL,
        data=SUPERUSER_CREDENTIALS,
        timeout=20,
    )
    response.raise_for_status()
    return response.json()["access_token"]

@pytest.mark.parametrize("nonexistent_id", [str(uuid.uuid4())])
def test_update_nonexistent_item(nonexistent_id):
    """
    Verify that updating a non-existent item returns 404 with the correct detail message.
    """
    token = get_superuser_token()
    headers = {"Authorization": f"Bearer {token}"}
    update_payload = {"title": "Updated Title", "description": "Updated description"}

    response = requests.put(
        ITEM_UPDATE_URL.format(item_id=nonexistent_id),
        json=update_payload,
        headers=headers,
        timeout=20,
    )

    assert response.status_code == 404, f"Expected 404, got {response.status_code}"
    json_body = response.json()
    assert "detail" in json_body, "Response JSON missing 'detail' field"
    assert json_body["detail"] == "Item not found", (
        f"Expected detail 'Item not found', got '{json_body['detail']}'"
    )
