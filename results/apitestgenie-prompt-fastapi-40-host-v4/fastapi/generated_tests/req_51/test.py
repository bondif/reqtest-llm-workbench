import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

@pytest.fixture(scope="module")
def user_credentials():
    """Return the test user credentials."""
    return {
        "email": "test51@example.com",
        "password": "oldpass123",
    }

def register_user(email, password):
    """Register a new user; ignore if already exists."""
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {"email": email, "password": password}
    response = requests.post(url, json=payload, timeout=20)
    # If user already exists, the API may return 422; we ignore that case.
    if response.status_code not in (200, 422):
        response.raise_for_status()
    return response

def get_token(email, password):
    """Obtain an OAuth2 access token."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "grant_type": "password",
        "username": email,
        "password": password,
    }
    response = requests.post(url, data=data, timeout=20)
    response.raise_for_status()
    return response.json()["access_token"]

def test_password_update_validation(user_credentials):
    # 1. Register the user
    register_user(user_credentials["email"], user_credentials["password"])

    # 2. Login to get token
    token = get_token(user_credentials["email"], user_credentials["password"])
    headers = {"Authorization": f"Bearer {token}"}

    # 3. Attempt to update password with 129 'a' characters
    url = f"{BASE_URL}/api/v1/users/me/password"
    new_password = "a" * 129
    payload = {
        "current_password": user_credentials["password"],
        "new_password": new_password,
    }
    response = requests.patch(url, json=payload, headers=headers, timeout=20)

    # 4. Assert that the API returns a 422 validation error
    assert response.status_code == 422, (
        f"Expected status 422, got {response.status_code}. "
        f"Response body: {response.text}"
    )
    # Optional: verify that the error message mentions the password length
    error_detail = response.json().get("detail", [])
    assert any(
        "new_password" in err.get("loc", []) and "maxLength" in err.get("msg", "")
        for err in error_detail
    ), "Validation error does not reference new_password maxLength"
