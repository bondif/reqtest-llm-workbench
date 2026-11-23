import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_user_registration_and_retrieval():
    """
    Test that a user can be registered, authenticated, and retrieved by ID.
    """
    # Generate a unique email address for this test run.
    # Using uuid4 ensures uniqueness across test executions.
    email = f"{uuid.uuid4()}@example.com"
    # Use a simple password that satisfies typical complexity rules.
    password = "TestPassword!123"

    # 1. Register a new user via the public signup endpoint.
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {"email": email, "password": password}
    signup_response = requests.post(
        signup_url,
        json=signup_payload,
        headers={"Content-Type": "application/json"},
        timeout=20,
    )
    # The specification defines a 200 response for successful signup.
    assert signup_response.status_code == 200, (
        f"Signup failed with status {signup_response.status_code}: "
        f"{signup_response.text}"
    )
    signup_data = signup_response.json()
    # Verify that the response contains the expected fields.
    assert "email" in signup_data, "Signup response missing 'email' field"
    assert "id" in signup_data, "Signup response missing 'id' field"
    assert signup_data["email"] == email, "Signup response email mismatch"
    user_id = signup_data["id"]

    # 2. Authenticate the newly created user to obtain an access token.
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {"username": email, "password": password}
    login_response = requests.post(
        login_url,
        data=login_payload,
        timeout=20,
    )
    # The specification defines a 200 response for successful login.
    assert login_response.status_code == 200, (
        f"Login failed with status {login_response.status_code}: "
        f"{login_response.text}"
    )
    login_data = login_response.json()
    assert "access_token" in login_data, "Login response missing 'access_token'"
    access_token = login_data["access_token"]

    # 3. Retrieve the user by ID using the access token.
    get_user_url = f"{BASE_URL}/api/v1/users/{user_id}"
    get_user_response = requests.get(
        get_user_url,
        headers={"Authorization": f"Bearer {access_token}"},
        timeout=20,
    )
    # The specification defines a 200 response for successful retrieval.
    assert 200 <= get_user_response.status_code < 300, (
        f"Get user failed with status {get_user_response.status_code}: "
        f"{get_user_response.text}"
    )
    get_user_data = get_user_response.json()
    # Verify that the response contains the expected fields and matches the
    # original data.
    assert "email" in get_user_data, "Get user response missing 'email' field"
    assert "id" in get_user_data, "Get user response missing 'id' field"
    assert get_user_data["email"] == email, "Retrieved email does not match"
    assert get_user_data["id"] == user_id, "Retrieved ID does not match"
    # The test does not assert additional fields such as 'is_active' or
    # 'is_superuser' because they are not required by the specification for
    # this requirement.
