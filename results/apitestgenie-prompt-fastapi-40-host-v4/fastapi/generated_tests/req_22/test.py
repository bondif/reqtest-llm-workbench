import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def get_superuser_token():
    """Obtain an OAuth2 access token using superuser credentials."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
        "scope": "",
        "client_id": "",
        "client_secret": "",
    }
    response = requests.post(url, data=data, timeout=20)
    response.raise_for_status()
    return response.json()["access_token"]

def create_user(token, email, password):
    """Create a new user using the provided access token."""
    url = f"{BASE_URL}/api/v1/users/"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "email": email,
        "password": password,
        # Optional fields can be omitted; defaults will be used
    }
    response = requests.post(url, json=payload, headers=headers, timeout=20)
    return response

@pytest.mark.integration
def test_superuser_create_user():
    # Step 1: Authenticate as superuser
    token = get_superuser_token()

    # Step 2: Generate random user credentials
    random_email = f"{uuid.uuid4()}@example.com"
    random_password = "Password123!"  # meets length constraints

    # Step 3: Create new user
    response = create_user(token, random_email, random_password)

    # Verify status code is 2xx
    assert 200 <= response.status_code < 300, f"Unexpected status code: {response.status_code}"

    data = response.json()

    # Verify response body contains expected fields
    assert data.get("email") == random_email, f"Email mismatch: expected {random_email}, got {data.get('email')}"
    assert "id" in data, "Response missing 'id' field"
    assert data.get("is_active") is True, f"is_active should be True, got {data.get('is_active')}"
