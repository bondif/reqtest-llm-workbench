import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
LOGIN_URL = f"{BASE_URL}/api/v1/login/access-token"
ITEMS_URL_TEMPLATE = f"{BASE_URL}/api/v1/items/{{item_id}}"

def get_superuser_token():
    """
    Authenticate as the superuser and return the access token.
    """
    data = {
        "username": "admin@example.com",
        "password": "password123",
    }
    # The login endpoint expects form-encoded data
    response = requests.post(LOGIN_URL, data=data, timeout=20)
    assert response.status_code == 200, f"Login failed with status {response.status_code}"
    json_resp = response.json()
    assert "access_token" in json_resp, "Login response missing access_token"
    return json_resp["access_token"]

def test_update_nonexistent_item_returns_404():
    """
    Authenticate as a superuser, attempt to update an item with a non-existent ID,
    and verify that the API responds with HTTP 404 and a detail message.
    """
    token = get_superuser_token()
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }

    # Generate a UUID that is unlikely to exist in the system
    nonexistent_id = str(uuid.uuid4())

    # Prepare a valid request body according to the OpenAPI spec
    payload = {
        "title": "Test Title",
        "description": "Test Description",
    }

    url = ITEMS_URL_TEMPLATE.format(item_id=nonexistent_id)
    response = requests.put(url, json=payload, headers=headers, timeout=20)

    # The spec does not document a 404 response for this operation,
    # but the requirement explicitly expects a 404 with a specific detail.
    assert response.status_code == 404, f"Expected 404, got {response.status_code}"
    json_resp = response.json()
    # The response body is expected to contain a 'detail' field with the value 'Item not found'.
    # This is an assumption based on the requirement; the spec does not define this error.
    assert "detail" in json_resp, "Response JSON missing 'detail' field"
    assert json_resp["detail"] == "Item not found", (
        f"Expected detail 'Item not found', got {json_resp['detail']}"
    )
    # Note: If the service returns a different error format or message,
    # this test will fail, indicating a defect in the implementation.
