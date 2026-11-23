import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
LOGIN_URL = f"{BASE_URL}/api/v1/login/access-token"
CREATE_USER_URL = f"{BASE_URL}/api/v1/private/users/"
GET_USER_URL_TEMPLATE = f"{BASE_URL}/api/v1/users/{{user_id}}"

TIMEOUT = 20  # seconds


def get_admin_token():
    """Obtain an OAuth2 access token for the admin user."""
    data = {
        "username": "admin@example.com",
        "password": "password123",
        "grant_type": "password",
    }
    resp = requests.post(LOGIN_URL, data=data, timeout=TIMEOUT)
    assert resp.status_code == 200, f"Login failed: {resp.status_code} {resp.text}"
    json_resp = resp.json()
    assert "access_token" in json_resp, "Token not found in login response"
    return json_resp["access_token"]


def create_user(token, email, password, full_name):
    """Create a new user via the protected endpoint."""
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"email": email, "password": password, "full_name": full_name}
    resp = requests.post(CREATE_USER_URL, json=payload, headers=headers, timeout=TIMEOUT)
    assert resp.status_code == 200, f"User creation failed: {resp.status_code} {resp.text}"
    json_resp = resp.json()
    # The spec requires email and id in the response
    assert "email" in json_resp, "Email missing in create response"
    assert "id" in json_resp, "ID missing in create response"
    return json_resp["id"], json_resp["email"]


def get_user_by_id(token, user_id):
    """Retrieve a user by ID."""
    headers = {"Authorization": f"Bearer {token}"}
    url = GET_USER_URL_TEMPLATE.format(user_id=user_id)
    resp = requests.get(url, headers=headers, timeout=TIMEOUT)
    return resp


@pytest.mark.timeout(TIMEOUT)
def test_retrieve_registered_user_by_id():
    """
    Test that retrieving a registered user by ID works as expected.
    """
    # Step 1: Authenticate as admin
    token = get_admin_token()

    # Step 2: Create a unique user
    unique_suffix = uuid.uuid4().hex[:8]
    email = f"testuser_{unique_suffix}@example.com"
    password = "TestPass123!"
    full_name = "Test User"
    user_id, created_email = create_user(token, email, password, full_name)

    # Step 3: Retrieve the user by ID
    resp = get_user_by_id(token, user_id)

    # Assert successful response
    assert resp.status_code == 200, f"GET user failed: {resp.status_code} {resp.text}"
    json_resp = resp.json()

    # Assert required fields are present
    assert "email" in json_resp, "Email missing in GET response"
    assert "id" in json_resp, "ID missing in GET response"

    # Assert that the retrieved email matches the created email
    assert json_resp["email"] == created_email, "Retrieved email does not match created email"

    # Optional: Verify that the ID in the response matches the requested ID
    assert json_resp["id"] == user_id, "Retrieved ID does not match requested ID"

    # Note: The spec does not require checking other fields; they are omitted to avoid
    # asserting undocumented behavior.
