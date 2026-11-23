import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def register_user(email: str, password: str, full_name: str = None):
    """Register a new user. Ignores 422 if user already exists."""
    payload = {"email": email, "password": password}
    if full_name:
        payload["full_name"] = full_name
    response = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=payload,
        timeout=20,
    )
    # If the user already exists, the API may return 422; we treat that as success for this test.
    if response.status_code not in (200, 422):
        response.raise_for_status()
    return response.json()

def login_user(username: str, password: str):
    """Login and return the access token."""
    data = {"username": username, "password": password}
    response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=data,
        timeout=20,
    )
    response.raise_for_status()
    return response.json()["access_token"]

@pytest.mark.timeout(30)
def test_create_item_with_empty_title():
    # 1. Register the user
    email = "test53@example.com"
    password = "validpass123"
    register_user(email, password)

    # 2. Login to obtain token
    token = login_user(email, password)
    headers = {"Authorization": f"Bearer {token}"}

    # 3. Attempt to create an item with an empty title
    item_payload = {"title": "", "description": "Test description"}
    response = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json=item_payload,
        headers=headers,
        timeout=20,
    )

    # 4. Assert that the API returns a 422 validation error
    assert response.status_code == 422, (
        f"Expected status 422, got {response.status_code}. "
        f"Response body: {response.text}"
    )

    # Optional: verify that the error message references the title field
    error_detail = response.json()
    assert "detail" in error_detail, "Response missing 'detail' key"
    # Check that at least one validation error refers to the 'title' field
    title_error = any(
        err.get("loc") and err["loc"][-1] == "title" for err in error_detail["detail"]
    )
    assert title_error, "Validation error does not reference the 'title' field"
