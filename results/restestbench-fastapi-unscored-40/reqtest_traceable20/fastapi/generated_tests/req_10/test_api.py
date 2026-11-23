import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
SUPERUSER_EMAIL = "admin@example.com"
SUPERUSER_PASSWORD = "password123"
TIMEOUT = 20  # seconds per request


def get_access_token(email: str, password: str) -> str:
    """
    Obtain an OAuth2 access token using the provided credentials.
    """
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "grant_type": "password",
        "username": email,
        "password": password,
    }
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    response = requests.post(login_url, data=data, headers=headers, timeout=TIMEOUT)
    assert response.status_code == 200, f"Login failed with status {response.status_code}"
    json_resp = response.json()
    assert "access_token" in json_resp, "Login response missing access_token"
    return json_resp["access_token"]


def test_delete_nonexistent_item_returns_404_and_detail():
    """
    Attempt to delete an item using superuser authentication with a non-existent item ID.
    Verify that the response status code is 404 and the response body contains a 'detail'
    field with the value 'Item not found'.
    """
    # Obtain superuser token
    token = get_access_token(SUPERUSER_EMAIL, SUPERUSER_PASSWORD)

    # Generate a UUID that is unlikely to exist in the database
    nonexistent_item_id = str(uuid.uuid4())

    delete_url = f"{BASE_URL}/api/v1/items/{nonexistent_item_id}"
    headers = {"Authorization": f"Bearer {token}"}

    # Perform the DELETE request
    response = requests.delete(delete_url, headers=headers, timeout=TIMEOUT)

    # Assert that the status code is 404 (Not Found)
    assert response.status_code == 404, (
        f"Expected status 404 for non-existent item deletion, got {response.status_code}"
    )

    # Parse the JSON response
    try:
        json_resp = response.json()
    except ValueError:
        pytest.fail("Response is not valid JSON")

    # Assert that the response contains a 'detail' field
    assert "detail" in json_resp, "Response JSON missing 'detail' field"

    # Assert that the 'detail' field has the expected value
    expected_detail = "Item not found"
    actual_detail = json_resp["detail"]
    assert actual_detail == expected_detail, (
        f"Expected detail '{expected_detail}', got '{actual_detail}'"
    )
