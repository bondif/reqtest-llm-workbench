import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
LOGIN_URL = f"{BASE_URL}/api/v1/login/access-token"
CREATE_USER_URL = f"{BASE_URL}/api/v1/users/"
GET_USER_URL_TEMPLATE = f"{BASE_URL}/api/v1/users/{{user_id}}"

TIMEOUT = 20  # seconds


def get_admin_token() -> str:
    """
    Obtain an OAuth2 access token for the admin user.
    """
    data = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
    }
    response = requests.post(LOGIN_URL, data=data, timeout=TIMEOUT)
    assert response.status_code == 200, f"Login failed: {response.status_code} {response.text}"
    token_data = response.json()
    assert "access_token" in token_data, "Token response missing 'access_token'"
    return token_data["access_token"]


def create_user(token: str, email: str, password: str, full_name: str = "Test User") -> str:
    """
    Create a new user via the API and return the user's UUID.
    """
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "email": email,
        "password": password,
        "full_name": full_name,
    }
    response = requests.post(CREATE_USER_URL, json=payload, headers=headers, timeout=TIMEOUT)
    assert response.status_code == 200, f"User creation failed: {response.status_code} {response.text}"
    user_data = response.json()
    assert "id" in user_data, "User creation response missing 'id'"
    return user_data["id"], user_data


def test_retrieve_user_by_id():
    """
    Test that a registered user can be retrieved by their UUID.
    """
    # Arrange: obtain admin token and create a unique user
    token = get_admin_token()
    unique_email = f"test-{uuid.uuid4()}@example.com"
    password = "Password123"  # meets min/max length constraints
    user_id, created_user = create_user(token, unique_email, password)

    # Act: retrieve the user by ID
    headers = {"Authorization": f"Bearer {token}"}
    get_url = GET_USER_URL_TEMPLATE.format(user_id=user_id)
    response = requests.get(get_url, headers=headers, timeout=TIMEOUT)

    # Assert: response status and content
    assert response.status_code == 200, f"Retrieval failed: {response.status_code} {response.text}"
    retrieved_user = response.json()
    assert isinstance(retrieved_user, dict), "Response JSON is not a dict"

    # Expected keys based on UserPublic schema
    expected_keys = {"id", "email", "is_active", "is_superuser", "full_name"}
    assert expected_keys.issubset(retrieved_user.keys()), f"Missing keys in response: {expected_keys - set(retrieved_user.keys())}"

    # Verify that the retrieved data matches the created user
    assert retrieved_user["id"] == user_id, "User ID mismatch"
    assert retrieved_user["email"] == unique_email, "Email mismatch"
    assert retrieved_user["is_active"] is True, "is_active should be True for new users"
    assert retrieved_user["is_superuser"] is False, "is_superuser should be False for new users"

    # The 'full_name' field may be null or a string; ensure it is present
    assert "full_name" in retrieved_user, "full_name key missing"
    # No assertion on the value of full_name because it can be None or a string

    # Uncertainty: The API may return additional fields not documented in UserPublic.
    # We do not assert on those to avoid false failures.
