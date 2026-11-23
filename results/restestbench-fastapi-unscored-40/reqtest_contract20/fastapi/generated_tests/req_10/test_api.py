import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
SUPERUSER_EMAIL = "admin@example.com"
SUPERUSER_PASSWORD = "password123"
TIMEOUT = 20  # seconds


def get_access_token(email: str, password: str) -> str:
    """
    Obtain an OAuth2 access token using the password flow.
    """
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    data = {"username": email, "password": password}
    response = requests.post(login_url, data=data, timeout=TIMEOUT)
    assert response.status_code == 200, f"Login failed: {response.status_code} {response.text}"
    json_resp = response.json()
    assert "access_token" in json_resp, "Login response missing access_token"
    return json_resp["access_token"]


def test_delete_nonexistent_item_superuser():
    """
    Attempt to delete an item using superuser authentication with a non-existent item ID.
    Verify that the response status code is 404 and the response body contains a 'detail'
    field with the value 'Item not found'.
    """
    # Obtain superuser token
    token = get_access_token(SUPERUSER_EMAIL, SUPERUSER_PASSWORD)

    # Generate a UUID that is unlikely to exist in the system
    nonexistent_id = str(uuid.uuid4())

    delete_url = f"{BASE_URL}/api/v1/items/{nonexistent_id}"
    headers = {"Authorization": f"Bearer {token}"}
    delete_response = requests.delete(delete_url, headers=headers, timeout=TIMEOUT)

    # Assert the status code is 404 as required
    assert delete_response.status_code == 404, (
        f"Expected status 404 for non-existent item deletion, got {delete_response.status_code}"
    )

    # Parse JSON response and assert the 'detail' field
    try:
        resp_json = delete_response.json()
    except ValueError:
        pytest.fail(f"Response is not valid JSON: {delete_response.text}")

    assert "detail" in resp_json, "Response JSON missing 'detail' field"
    assert resp_json["detail"] == "Item not found", (
        f"Expected detail 'Item not found', got {resp_json.get('detail')}"
    )
