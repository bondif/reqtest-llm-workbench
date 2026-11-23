import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_item_creation_rejects_null_title():
    """
    Verify that creating an item with a null title is rejected.
    The API should return a 422 Unprocessable Entity response.
    """
    # 1. Create a unique user
    unique_email = f"{uuid.uuid4()}@example.com"
    signup_payload = {
        "email": unique_email,
        "password": "Password123",
        "full_name": "Test User",
    }
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=signup_payload,
        timeout=TIMEOUT,
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_data = signup_resp.json()
    assert "id" in signup_data, "Signup response missing user id"

    # 2. Log in to obtain an access token
    login_payload = {
        "grant_type": "password",
        "username": unique_email,
        "password": "Password123",
        "scope": "",
        "client_id": None,
        "client_secret": None,
    }
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload,
        timeout=TIMEOUT,
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    token = login_resp.json().get("access_token")
    assert token, "Login response missing access_token"

    # 3. Attempt to create an item with a null title
    item_payload = {
        "title": None,  # Explicitly set to null
        "description": "A test item with null title",
    }
    headers = {"Authorization": f"Bearer {token}"}
    create_resp = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json=item_payload,
        headers=headers,
        timeout=TIMEOUT,
    )

    # 4. Assert that the response indicates a validation error
    assert create_resp.status_code == 422, (
        f"Expected 422 for null title, got {create_resp.status_code}: {create_resp.text}"
    )

    # 5. Verify that the response contains validation details
    detail = create_resp.json().get("detail")
    assert detail is not None, "Response missing 'detail' key for validation errors"
    assert isinstance(detail, list), "'detail' should be a list of errors"

    # 6. Ensure that one of the errors refers to the 'title' field
    title_error_found = any(
        "title" in error.get("loc", []) for error in detail if isinstance(error, dict)
    )
    assert title_error_found, (
        "Validation errors do not reference the 'title' field as expected"
    )
