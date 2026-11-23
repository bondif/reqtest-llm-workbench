import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

SUPERUSER_EMAIL = "admin@example.com"
SUPERUSER_PASSWORD = "password123"

PRIVATE_USER_EMAIL = "pollo@listo.com"
PRIVATE_USER_PASSWORD = "password123"
PRIVATE_USER_FULL_NAME = "Pollo Listo"


def get_token(email: str, password: str) -> str:
    """
    Obtain an OAuth2 access token using the password grant.
    """
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "grant_type": "password",
        "username": email,
        "password": password,
    }
    response = requests.post(url, data=data, timeout=20)
    assert response.status_code == 200, f"Login failed: {response.status_code} {response.text}"
    json_resp = response.json()
    assert "access_token" in json_resp, "Token not found in login response"
    assert isinstance(json_resp["access_token"], str) and json_resp["access_token"], "Empty access token"
    return json_resp["access_token"]


def create_private_user(token: str, email: str, password: str, full_name: str) -> dict:
    """
    Create a private user via the public endpoint.
    """
    url = f"{BASE_URL}/api/v1/private/users/"
    payload = {
        "email": email,
        "password": password,
        "full_name": full_name,
    }
    headers = {"Content-Type": "application/json"}
    response = requests.post(url, json=payload, headers=headers, timeout=20)
    assert response.status_code == 200, f"Private user creation failed: {response.status_code} {response.text}"
    json_resp = response.json()
    # Expected fields: id, email, full_name, is_active, is_superuser
    for field in ("id", "email", "full_name", "is_active", "is_superuser"):
        assert field in json_resp, f"Missing field '{field}' in private user creation response"
    # Validate UUID format
    try:
        uuid_obj = uuid.UUID(json_resp["id"])
    except ValueError:
        pytest.fail(f"Invalid UUID returned for user id: {json_resp['id']}")
    return json_resp


def get_user_by_id(token: str, user_id: str) -> dict:
    """
    Retrieve a user by ID using the authenticated endpoint.
    """
    url = f"{BASE_URL}/api/v1/users/{user_id}"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(url, headers=headers, timeout=20)
    assert response.status_code == 200, f"Get user by ID failed: {response.status_code} {response.text}"
    json_resp = response.json()
    # Expected fields: id, email, full_name, is_active, is_superuser
    for field in ("id", "email", "full_name", "is_active", "is_superuser"):
        assert field in json_resp, f"Missing field '{field}' in get user response"
    return json_resp


def test_create_and_retrieve_private_user():
    """
    Test creating a private user and retrieving it by ID.
    """
    # 1. Authenticate as superuser to obtain a token
    token = get_token(SUPERUSER_EMAIL, SUPERUSER_PASSWORD)

    # 2. Create a private user
    created_user = create_private_user(
        token=token,
        email=PRIVATE_USER_EMAIL,
        password=PRIVATE_USER_PASSWORD,
        full_name=PRIVATE_USER_FULL_NAME,
    )

    # 3. Verify the created user data
    assert created_user["email"] == PRIVATE_USER_EMAIL, "Email mismatch after creation"
    assert created_user["full_name"] == PRIVATE_USER_FULL_NAME, "Full name mismatch after creation"
    assert created_user["is_active"] is True, "is_active should be True for new user"
    assert created_user["is_superuser"] is False, "is_superuser should be False for private user"

    # 4. Retrieve the user by ID
    retrieved_user = get_user_by_id(token=token, user_id=created_user["id"])

    # 5. Verify that the retrieved data matches the created data
    assert retrieved_user["id"] == created_user["id"], "User ID mismatch between creation and retrieval"
    assert retrieved_user["email"] == created_user["email"], "Email mismatch between creation and retrieval"
    assert retrieved_user["full_name"] == created_user["full_name"], "Full name mismatch between creation and retrieval"
    assert retrieved_user["is_active"] == created_user["is_active"], "is_active mismatch between creation and retrieval"
    assert retrieved_user["is_superuser"] == created_user["is_superuser"], "is_superuser mismatch between creation and retrieval"

    # 6. Ensure the token type is bearer (as per spec)
    # (This is indirectly verified by successful authenticated requests above)

    # Note: The test assumes that the service allows creating a private user without authentication
    # and that the superuser credentials are valid. If the service changes these behaviors,
    # the test will fail accordingly.
