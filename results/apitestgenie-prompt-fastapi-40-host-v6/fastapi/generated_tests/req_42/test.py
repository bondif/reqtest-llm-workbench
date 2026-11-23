import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def get_superuser_token():
    """
    Authenticate as the superuser and return the access token.
    """
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
    }
    response = requests.post(url, data=data, timeout=20)
    response.raise_for_status()
    token = response.json()["access_token"]
    return token

@pytest.mark.integration
def test_delete_nonexistent_user():
    """
    Verify that deleting a user that does not exist returns 404 and the correct error detail.
    """
    # Step 1: Obtain superuser token
    token = get_superuser_token()
    headers = {"Authorization": f"Bearer {token}"}

    # Step 2: Generate a random UUID that is guaranteed not to exist
    random_user_id = uuid.uuid4()

    # Step 3: Attempt to delete the non‑existent user
    delete_url = f"{BASE_URL}/api/v1/users/{random_user_id}"
    response = requests.delete(delete_url, headers=headers, timeout=20)

    # Step 4: Assertions
    assert response.status_code == 404, (
        f"Expected status 404, got {response.status_code}. "
        f"Response body: {response.text}"
    )
    json_body = response.json()
    assert "detail" in json_body, (
        f"Response JSON does not contain 'detail' field. "
        f"Response body: {json_body}"
    )
    assert json_body["detail"] == "User not found", (
        f"Expected detail 'User not found', got '{json_body['detail']}'. "
        f"Response body: {json_body}"
    )
