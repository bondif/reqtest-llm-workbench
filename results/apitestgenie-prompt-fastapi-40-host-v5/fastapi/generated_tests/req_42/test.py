import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
SUPERUSER_CREDENTIALS = {
    "username": "admin@example.com",
    "password": "password123",
}

def get_superuser_token():
    """Authenticate as superuser and return the access token."""
    token_url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "grant_type": "password",
        "username": SUPERUSER_CREDENTIALS["username"],
        "password": SUPERUSER_CREDENTIALS["password"],
    }
    response = requests.post(token_url, data=payload, timeout=20)
    assert response.status_code == 200, f"Token request failed: {response.text}"
    token_data = response.json()
    assert "access_token" in token_data, "Token response missing 'access_token'"
    return token_data["access_token"]

@pytest.mark.parametrize("nonexistent_user_id", [str(uuid.uuid4())])
def test_delete_nonexistent_user_as_superuser(nonexistent_user_id):
    """
    Verify that deleting a non‑existent user returns 404 and the correct error detail.
    """
    token = get_superuser_token()
    headers = {"Authorization": f"Bearer {token}"}
    delete_url = f"{BASE_URL}/api/v1/users/{nonexistent_user_id}"
    response = requests.delete(delete_url, headers=headers, timeout=20)

    # Assert the status code is 404
    assert response.status_code == 404, f"Expected 404, got {response.status_code}"

    # Assert the JSON body contains the expected detail message
    json_body = response.json()
    assert "detail" in json_body, "Response JSON missing 'detail' field"
    assert json_body["detail"] == "User not found", (
        f"Expected detail 'User not found', got '{json_body['detail']}'"
    )
