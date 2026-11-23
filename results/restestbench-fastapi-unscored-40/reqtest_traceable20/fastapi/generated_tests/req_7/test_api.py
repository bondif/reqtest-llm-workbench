import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
LOGIN_URL = f"{BASE_URL}/api/v1/login/access-token"
ITEM_UPDATE_URL_TEMPLATE = f"{BASE_URL}/api/v1/items/{{item_id}}"

def get_superuser_token():
    """
    Obtain an OAuth2 access token for the superuser.
    """
    data = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
    }
    response = requests.post(LOGIN_URL, data=data, timeout=20)
    assert response.status_code == 200, f"Login failed with status {response.status_code}"
    json_resp = response.json()
    assert "access_token" in json_resp, "Token not found in login response"
    return json_resp["access_token"]

def test_update_nonexistent_item_returns_404():
    """
    Authenticate as a superuser and attempt to update an item with a non-existent ID.
    Verify that the API responds with HTTP 404 and a detail message 'Item not found'.
    """
    token = get_superuser_token()
    headers = {"Authorization": f"Bearer {token}"}

    # Generate a random UUID that is unlikely to exist in the database
    nonexistent_id = str(uuid.uuid4())

    # Prepare a minimal update payload
    update_payload = {
        "title": "Updated Title",
        "description": "Updated Description"
    }

    update_url = ITEM_UPDATE_URL_TEMPLATE.format(item_id=nonexistent_id)
    response = requests.put(update_url, json=update_payload, headers=headers, timeout=20)

    # Assert that the response status code is 404
    assert response.status_code == 404, f"Expected 404, got {response.status_code}"

    # Assert that the response body contains the expected detail message
    try:
        resp_json = response.json()
    except ValueError:
        pytest.fail("Response is not valid JSON")

    assert "detail" in resp_json, "Response JSON does not contain 'detail' field"
    assert resp_json["detail"] == "Item not found", (
        f"Expected detail 'Item not found', got '{resp_json['detail']}'"
    )
    # No other assertions are made to avoid testing undocumented behavior.
