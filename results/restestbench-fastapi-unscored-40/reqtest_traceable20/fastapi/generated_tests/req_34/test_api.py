import uuid
import random
import string
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def generate_random_email() -> str:
    """Generate a unique random email address."""
    return f"{uuid.uuid4().hex[:8]}@example.com"


def generate_random_password(length: int = 12) -> str:
    """Generate a random password of given length."""
    chars = string.ascii_letters + string.digits
    return "".join(random.choices(chars, k=length))


def generate_random_full_name() -> str:
    """Generate a unique random full name."""
    return f"Test User {uuid.uuid4().hex[:6]}"


@pytest.mark.timeout(TIMEOUT)
def test_user_registration_and_login():
    # Generate unique test data
    email = generate_random_email()
    password = generate_random_password()
    full_name = generate_random_full_name()

    # 1. Register a new user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": email,
        "password": password,
        "full_name": full_name,
    }
    signup_response = requests.post(
        signup_url, json=signup_payload, timeout=TIMEOUT
    )
    # Assert that the registration succeeded with status code 200
    assert signup_response.status_code == 200, (
        f"Expected status 200 on signup, got {signup_response.status_code}"
    )
    signup_data = signup_response.json()
    # Assert that the returned email matches the one we sent
    assert signup_data.get("email") == email, (
        f"Expected email '{email}' in response, got '{signup_data.get('email')}'"
    )
    # Assert that the returned full_name matches the one we sent
    assert signup_data.get("full_name") == full_name, (
        f"Expected full_name '{full_name}' in response, got '{signup_data.get('full_name')}'"
    )

    # 2. Login with the newly created credentials
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "grant_type": "password",
        "username": email,
        "password": password,
        "scope": "",
    }
    login_response = requests.post(
        login_url, data=login_payload, timeout=TIMEOUT
    )
    # Assert that the login succeeded with status code 200
    assert login_response.status_code == 200, (
        f"Expected status 200 on login, got {login_response.status_code}"
    )
    login_data = login_response.json()
    # Assert that an access token is returned
    assert "access_token" in login_data, (
        "Login response does not contain 'access_token'"
    )
    # Optional: assert token_type is 'bearer' if desired
    assert login_data.get("token_type") == "bearer", (
        f"Expected token_type 'bearer', got '{login_data.get('token_type')}'"
    )
    # If any of the above assertions fail, the test will fail, indicating a defect.
