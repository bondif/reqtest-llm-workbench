import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
LOGIN_ENDPOINT = f"{BASE_URL}/api/v1/login/access-token"
USERS_ENDPOINT = f"{BASE_URL}/api/v1/users/"

@pytest.fixture(scope="session")
def session():
    """Reusable requests session."""
    return requests.Session()

@pytest.fixture(scope="session")
def superuser_token(session):
    """Obtain an access token for the superuser."""
    data = {
        "username": "admin@example.com",
        "password": "password123",
        "grant_type": "password",
    }
    resp = session.post(LOGIN_ENDPOINT, data=data, timeout=20)
    assert resp.status_code == 200, f"Login failed with status {resp.status_code}"
    token_data = resp.json()
    assert "access_token" in token_data, "Token response missing 'access_token'"
    assert token_data.get("token_type") == "bearer", "Token type is not 'bearer'"
    assert isinstance(token_data["access_token"], str) and token_data["access_token"], "Access token is empty"
    return token_data["access_token"]

@pytest.fixture
def auth_headers(superuser_token):
    """Authorization headers for authenticated requests."""
    return {"Authorization": f"Bearer {superuser_token}"}

@pytest.fixture
def initial_user_count(session, auth_headers):
    """Get the initial count of users before test."""
    resp = session.get(USERS_ENDPOINT, headers=auth_headers, timeout=20)
    assert resp.status_code == 200, f"GET users failed with status {resp.status_code}"
    data = resp.json()
    assert "count" in data, "Response missing 'count'"
    assert "data" in data, "Response missing 'data'"
    return data["count"]

def test_superuser_creates_and_retrieves_users(session, auth_headers, initial_user_count):
    # Create two random users
    created_users = []
    for _ in range(2):
        email = f"{uuid.uuid4()}@example.com"
        password = "Password123!"
        full_name = f"Test User {uuid.uuid4()}"
        payload = {
            "email": email,
            "password": password,
            "full_name": full_name,
        }
        resp = session.post(USERS_ENDPOINT, json=payload, headers=auth_headers, timeout=20)
        # The spec defines a 200 response for user creation
        assert resp.status_code == 200, f"User creation failed with status {resp.status_code}"
        user = resp.json()
        # Verify returned user structure
        assert "id" in user, "Created user missing 'id'"
        assert user["email"] == email, "Email mismatch in created user"
        assert user.get("is_active") is True, "is_active should be True for new user"
        assert user.get("is_superuser") is False, "is_superuser should be False for new user"
        # full_name may be null; if provided, it should match
        if user.get("full_name") is not None:
            assert user["full_name"] == full_name, "full_name mismatch in created user"
        created_users.append(user)

    # Retrieve all users and verify the new users are present
    resp = session.get(USERS_ENDPOINT, headers=auth_headers, timeout=20)
    assert resp.status_code == 200, f"GET users failed with status {resp.status_code}"
    data = resp.json()
    assert "count" in data, "Response missing 'count'"
    assert "data" in data, "Response missing 'data'"
    assert isinstance(data["data"], list), "'data' should be a list"
    # Count should have increased by 2
    expected_count = initial_user_count + 2
    assert data["count"] == expected_count, f"Expected user count {expected_count}, got {data['count']}"
    # Verify that the count matches the length of the data list
    assert data["count"] == len(data["data"]), "Count does not match number of users returned"

    # Build sets for quick lookup
    returned_emails = {user["email"] for user in data["data"]}
    returned_ids = {user["id"] for user in data["data"]}

    for user in created_users:
        assert user["email"] in returned_emails, f"Created user email {user['email']} not found in list"
        assert user["id"] in returned_ids, f"Created user id {user['id']} not found in list"
        # Verify that the returned user has the expected attributes
        returned_user = next(u for u in data["data"] if u["id"] == user["id"])
        assert returned_user["email"] == user["email"], "Email mismatch in retrieved user"
        assert returned_user.get("is_active") is True, "is_active should be True in retrieved user"
        assert returned_user.get("is_superuser") is False, "is_superuser should be False in retrieved user"
        if returned_user.get("full_name") is not None:
            assert returned_user["full_name"] == user.get("full_name"), "full_name mismatch in retrieved user"

    # Verify content type header
    assert resp.headers.get("Content-Type", "").startswith("application/json"), "Response Content-Type is not application/json"

    # Note: The API spec defines 200 for user creation; if it changes to 201, this test will fail.
