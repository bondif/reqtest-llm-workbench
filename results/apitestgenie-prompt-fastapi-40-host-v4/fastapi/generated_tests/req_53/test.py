import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def register_user(email: str, password: str, full_name: str = None) -> bool:
    """Register a new user. Returns True if registration succeeded or user already exists."""
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {"email": email, "password": password}
    if full_name:
        payload["full_name"] = full_name
    response = requests.post(url, json=payload, timeout=20)
    # 200 OK means user created; 422 may mean user already exists
    return response.status_code == 200

def login_user(username: str, password: str) -> str:
    """Login and return the access token."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "username": username,
        "password": password,
        # grant_type, scope, client_id, client_secret are optional
    }
    response = requests.post(url, data=data, timeout=20)
    response.raise_for_status()
    return response.json()["access_token"]

def create_item(token: str, title: str, description: str = None) -> requests.Response:
    """Create an item with the given title and description."""
    url = f"{BASE_URL}/api/v1/items/"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    return requests.post(url, json=payload, headers=headers, timeout=20)

@pytest.mark.integration
def test_create_item_with_empty_title():
    """
    Test that creating an item with an empty title fails with a 422 validation error.
    """
    email = "test53@example.com"
    password = "validpass123"

    # 1. Register the user (ignore if already exists)
    register_user(email, password)

    # 2. Login to obtain token
    token = login_user(email, password)

    # 3. Attempt to create an item with an empty title
    response = create_item(token, title="", description="Test description")

    # 4. Assert that the API returns a 422 status code
    assert response.status_code == 422, (
        f"Expected status 422, got {response.status_code}. "
        f"Response body: {response.text}"
    )

    # Optional: verify that the response contains a validation error detail
    json_resp = response.json()
    assert "detail" in json_resp, "Response JSON should contain 'detail' field"
    assert isinstance(json_resp["detail"], list), "'detail' should be a list of errors"
