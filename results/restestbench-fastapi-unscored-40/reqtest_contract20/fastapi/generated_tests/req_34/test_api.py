import uuid
import random
import string
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def generate_random_email() -> str:
    """Generate a unique email address for testing."""
    return f"{uuid.uuid4().hex}@example.com"


def generate_random_password(length: int = 12) -> str:
    """Generate a random password consisting of letters and digits."""
    chars = string.ascii_letters + string.digits
    return "".join(random.choice(chars) for _ in range(length))


def generate_random_full_name() -> str:
    """Generate a unique full name for testing."""
    # The OpenAPI spec does not specify any constraints on full_name,
    # so we use a simple human‑readable string with a unique suffix.
    return f"Test User {uuid.uuid4().hex[:6]}"


@pytest.mark.timeout(TIMEOUT)
def test_user_registration_and_login():
    """
    Test that a new user can be registered and subsequently logged in.
    """
    # Generate unique test data
    email = generate_random_email()
    password = generate_random_password()
    full_name = generate_random_full_name()

    # 1. Register the user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": email,
        "password": password,
        "full_name": full_name,
    }
    signup_response = requests.post(
        signup_url,
        json=signup_payload,
        timeout=TIMEOUT,
    )
    assert signup_response.status_code == 200, (
        f"Expected status 200 on signup, got {signup_response.status_code}"
    )
    signup_data = signup_response.json()
    # The spec requires 'email' and 'id' in the response; 'full_name' is nullable.
    assert signup_data.get("email") == email, (
        f"Signup response email mismatch: expected {email}, got {signup_data.get('email')}"
    )
    assert signup_data.get("full_name") == full_name, (
        f"Signup response full_name mismatch: expected {full_name}, got {signup_data.get('full_name')}"
    )
    # Ensure an ID is returned
    assert "id" in signup_data, "Signup response missing 'id' field"

    # 2. Login with the newly created credentials
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": email,
        "password": password,
    }
    login_response = requests.post(
        login_url,
        data=login_payload,
        timeout=TIMEOUT,
    )
    assert login_response.status_code == 200, (
        f"Expected status 200 on login, got {login_response.status_code}"
    )
    login_data = login_response.json()
    # The spec requires 'access_token' in the response
    assert "access_token" in login_data, "Login response missing 'access_token' field"
    # Optionally, we could verify that the token can be used to access a protected endpoint,
    # but the requirement only asks to confirm that login succeeds.

    # If we wanted to be thorough, we could test the token by calling a protected endpoint:
    # token = login_data["access_token"]
    # headers = {"Authorization": f"Bearer {token}"}
    # test_token_url = f"{BASE_URL}/api/v1/login/test-token"
    # test_token_response = requests.post(test_token_url, headers=headers, timeout=TIMEOUT)
    # assert test_token_response.status_code == 200, "Token test failed"

    # End of test
    return
