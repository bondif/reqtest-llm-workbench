import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def get_superuser_token():
    """Obtain an OAuth2 access token for the superuser."""
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
    }
    response = requests.post(login_url, data=payload, timeout=20)
    response.raise_for_status()
    return response.json()["access_token"]

@pytest.mark.parametrize("non_existent_id", [str(uuid.uuid4())])
def test_delete_nonexistent_item_returns_404(non_existent_id):
    """
    Attempt to delete an item that does not exist using superuser credentials.
    Expect a 404 response with a detail message.
    """
    token = get_superuser_token()
    headers = {"Authorization": f"Bearer {token}"}
    delete_url = f"{BASE_URL}/api/v1/items/{non_existent_id}"
    response = requests.delete(delete_url, headers=headers, timeout=20)

    # Verify status code
    assert response.status_code == 404, (
        f"Expected 404, got {response.status_code}. "
        f"Response body: {response.text}"
    )

    # Verify response body contains the expected detail message
    try:
        data = response.json()
    except ValueError:
        pytest.fail(f"Response is not valid JSON: {response.text}")

    assert "detail" in data, f"Response JSON missing 'detail': {data}"
    assert data["detail"] == "Item not found", (
        f"Expected detail 'Item not found', got '{data['detail']}'"
    )
