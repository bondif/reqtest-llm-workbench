import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

def get_access_token() -> str:
    """
    Obtain an OAuth2 access token using the password flow.
    The OpenAPI spec declares the token URL as /api/v1/login/access-token.
    The request body is not explicitly defined in the spec, but the standard
    OAuth2 password flow expects form data with grant_type, username, and password.
    """
    token_url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "grant_type": "password",
        "username": "admin",
        "password": "admin",
    }
    response = requests.post(token_url, data=data, timeout=TIMEOUT)
    response.raise_for_status()
    json_resp = response.json()
    # The spec does not specify the exact field name for the token, but the
    # typical response contains an "access_token" field.
    return json_resp["access_token"]

def test_item_creation_rejects_title_longer_than_255_characters():
    """
    Test that creating an item with a title longer than 255 characters
    results in a 422 Validation Error.
    """
    token = get_access_token()
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    # Create a title with exactly 256 characters
    long_title = "a" * 256
    payload = {
        "title": long_title,
        # description is optional; include it to satisfy the schema
        "description": "Test description",
    }
    create_url = f"{BASE_URL}/api/v1/items/"
    response = requests.post(create_url, json=payload, headers=headers, timeout=TIMEOUT)

    # The operation defines a 422 error response for validation errors.
    assert response.status_code == 422, (
        f"Expected status code 422 for title length validation, "
        f"got {response.status_code} with body: {response.text}"
    )
    # The exact structure of the 422 response body is not specified in the spec,
    # so we only assert the status code. If the service returns a detailed
    # error message, it can be inspected manually.
