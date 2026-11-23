import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def get_superuser_token():
    """Retrieve an OAuth2 access token for the superuser."""
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
        "scope": "",
    }
    response = requests.post(login_url, data=payload, timeout=20)
    assert response.status_code == 200, f"Login failed: {response.text}"
    token_data = response.json()
    assert "access_token" in token_data, "Token not found in response"
    return token_data["access_token"]

@pytest.mark.parametrize("nonexistent_id", [str(uuid.uuid4())])
def test_update_nonexistent_item(nonexistent_id):
    """
    Test that updating a non-existent item returns 404 with the correct detail message.
    """
    token = get_superuser_token()
    update_url = f"{BASE_URL}/api/v1/items/{nonexistent_id}"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    update_payload = {
        "title": "Updated Title",
        "description": "Updated Description",
    }
    response = requests.put(update_url, json=update_payload, headers=headers, timeout=20)

    # Verify HTTP status code
    assert response.status_code == 404, f"Expected 404, got {response.status_code}: {response.text}"

    # Verify response body contains the expected detail message
    try:
        resp_json = response.json()
    except ValueError:
        pytest.fail(f"Response is not valid JSON: {response.text}")

    assert "detail" in resp_json, "Response JSON does not contain 'detail' field"
    assert resp_json["detail"] == "Item not found", f"Unexpected detail message: {resp_json['detail']}"
