import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def get_superuser_token():
    """
    Authenticate as the superuser and return the bearer token.
    """
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
    }
    response = requests.post(url, data=data, timeout=20)
    assert response.status_code == 200, f"Login failed: {response.text}"
    token = response.json().get("access_token")
    assert token, "No access_token in login response"
    return token

def test_delete_nonexistent_user():
    """
    Verify that attempting to delete a non‑existent user returns 404
    with the expected detail message.
    """
    token = get_superuser_token()
    headers = {"Authorization": f"Bearer {token}"}

    # Generate a random UUID that is unlikely to exist in the system
    random_user_id = str(uuid.uuid4())

    delete_url = f"{BASE_URL}/api/v1/users/{random_user_id}"
    response = requests.delete(delete_url, headers=headers, timeout=20)

    # Expect a 404 Not Found response
    assert response.status_code == 404, (
        f"Expected 404, got {response.status_code}: {response.text}"
    )

    # Verify the JSON body contains the correct detail message
    json_body = response.json()
    assert "detail" in json_body, "Response JSON missing 'detail' field"
    assert json_body["detail"] == "User not found", (
        f"Unexpected detail message: {json_body['detail']}"
    )
