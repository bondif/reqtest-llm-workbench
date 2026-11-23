import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def get_superuser_token():
    """Obtain an OAuth2 access token for the superuser."""
    token_url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
        "scope": "",
    }
    response = requests.post(token_url, data=payload, timeout=20)
    assert response.status_code == 200, f"Token request failed: {response.text}"
    token_data = response.json()
    assert "access_token" in token_data, "Token response missing 'access_token'"
    return token_data["access_token"]

@pytest.mark.parametrize("nonexistent_id", [str(uuid.uuid4())])
def test_update_nonexistent_item_returns_404(nonexistent_id):
    """
    Test that updating an item with a non-existent ID returns 404
    and the expected error detail.
    """
    # Step 1: Authenticate as superuser
    token = get_superuser_token()
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }

    # Step 2: Prepare update payload
    update_payload = {
        "title": "Updated Title",
        "description": "Updated Description",
    }

    # Step 3: Attempt to update the non-existent item
    update_url = f"{BASE_URL}/api/v1/items/{nonexistent_id}"
    response = requests.put(update_url, json=update_payload, headers=headers, timeout=20)

    # Step 4: Assertions
    assert response.status_code == 404, (
        f"Expected 404, got {response.status_code}: {response.text}"
    )
    assert response.headers.get("content-type", "").startswith(
        "application/json"
    ), "Response is not JSON"
    response_json = response.json()
    assert "detail" in response_json, "Response JSON missing 'detail' field"
    assert response_json["detail"] == "Item not found", (
        f"Unexpected detail message: {response_json['detail']}"
    )
