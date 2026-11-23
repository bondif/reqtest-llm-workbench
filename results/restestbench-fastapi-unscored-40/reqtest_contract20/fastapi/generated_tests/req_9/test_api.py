import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds per request

def get_superuser_token():
    """
    Authenticate as the superuser and return the access token.
    """
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    # The spec defines the login request body as application/x-www-form-urlencoded
    data = {
        "username": "admin@example.com",
        "password": "password123",
    }
    response = requests.post(login_url, data=data, timeout=TIMEOUT)
    assert response.status_code == 200, f"Login failed: {response.status_code} {response.text}"
    json_resp = response.json()
    assert "access_token" in json_resp, "Login response missing access_token"
    return json_resp["access_token"]

def create_item(token, title):
    """
    Create an item with the given title and return its ID.
    """
    create_url = f"{BASE_URL}/api/v1/items/"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    response = requests.post(create_url, json=payload, headers=headers, timeout=TIMEOUT)
    assert response.status_code == 200, f"Item creation failed: {response.status_code} {response.text}"
    json_resp = response.json()
    assert "id" in json_resp, "Create item response missing id"
    return json_resp["id"]

def delete_item(token, item_id):
    """
    Delete the item with the given ID and return the response JSON.
    """
    delete_url = f"{BASE_URL}/api/v1/items/{item_id}"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.delete(delete_url, headers=headers, timeout=TIMEOUT)
    assert response.status_code == 200, f"Item deletion failed: {response.status_code} {response.text}"
    json_resp = response.json()
    # The requirement explicitly expects the message "Item deleted successfully"
    assert json_resp.get("message") == "Item deleted successfully", (
        f"Unexpected deletion message: {json_resp.get('message')}"
    )
    return json_resp

def get_item(token, item_id):
    """
    Retrieve the item with the given ID.
    """
    get_url = f"{BASE_URL}/api/v1/items/{item_id}"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(get_url, headers=headers, timeout=TIMEOUT)
    return response

@pytest.mark.timeout(TIMEOUT)
def test_superuser_create_and_delete_item():
    """
    Test that a superuser can create an item, delete it, and that the item is no longer retrievable.
    """
    # Authenticate as superuser
    token = get_superuser_token()

    # Create a unique item
    unique_title = f"Test Item {uuid.uuid4()}"
    item_id = create_item(token, unique_title)

    # Delete the created item
    delete_resp = delete_item(token, item_id)

    # Verify deletion response contains the expected message
    # (Already asserted in delete_item, but we keep a separate assertion for traceability)
    assert delete_resp.get("message") == "Item deleted successfully", (
        f"Deletion message mismatch: {delete_resp.get('message')}"
    )

    # Attempt to retrieve the deleted item; expect 404
    get_resp = get_item(token, item_id)
    # The OpenAPI spec does not explicitly document the 404 response for GET,
    # but the requirement expects a 404 after deletion.
    assert get_resp.status_code == 404, (
        f"Expected 404 after deletion, got {get_resp.status_code} {get_resp.text}"
    )
    # Optionally, we could check that the response body indicates not found,
    # but the spec does not define the error schema, so we only check status code.
