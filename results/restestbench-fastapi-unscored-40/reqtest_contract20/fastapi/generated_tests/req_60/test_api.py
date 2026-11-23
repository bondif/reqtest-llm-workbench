import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

@pytest.fixture
def signup_user():
    """Register a new user and return the user data."""
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": "test60@example.com",
        "password": "validpass123"
    }
    response = requests.post(signup_url, json=payload, timeout=TIMEOUT)
    assert response.status_code == 200, f"Signup failed: {response.text}"
    data = response.json()
    assert "email" in data and data["email"] == payload["email"]
    assert "id" in data
    return data

@pytest.fixture
def auth_token(signup_user):
    """Login with the registered user and return the access token."""
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "username": signup_user["email"],
        "password": "validpass123"
    }
    response = requests.post(login_url, data=payload, timeout=TIMEOUT)
    assert response.status_code == 200, f"Login failed: {response.text}"
    token_data = response.json()
    assert "access_token" in token_data
    return token_data["access_token"]

def test_invalid_uuid_item_access(auth_token):
    """
    Attempt to GET an item with an invalid UUID format and verify a 422 response.
    Note: The OpenAPI specification provided does not declare the /api/v1/items/{item_id}
    endpoint. This test assumes the live service implements it as described in the
    requirement. If the endpoint is not present, the test will fail with a 404 status.
    """
    invalid_item_url = f"{BASE_URL}/api/v1/items/not-a-uuid"
    headers = {"Authorization": f"Bearer {auth_token}"}
    response = requests.get(invalid_item_url, headers=headers, timeout=TIMEOUT)
    assert response.status_code == 422, f"Expected 422, got {response.status_code}: {response.text}"
    # The response body should contain validation error details, but the exact structure
    # is not specified in the OpenAPI spec, so we only check the status code.
