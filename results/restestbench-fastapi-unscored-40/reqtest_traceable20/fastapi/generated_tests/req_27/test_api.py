import uuid
import random
import string

import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def random_email() -> str:
    """Generate a unique random email address."""
    return f"{uuid.uuid4()}@example.com"


def random_password(length: int = 8) -> str:
    """Generate a random lowercase password of given length."""
    return "".join(random.choices(string.ascii_lowercase, k=length))


@pytest.mark.timeout(TIMEOUT)
def test_normal_user_cannot_create_user():
    """
    Test that a normal (non-superuser) user cannot create a new user.
    The test registers a new normal user, obtains an access token,
    then attempts to create another user using that token and expects
    a 403 Forbidden response.
    """
    # 1. Register a new normal user
    reg_email = random_email()
    reg_password = random_password()
    signup_payload = {"email": reg_email, "password": reg_password}
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=signup_payload,
        timeout=TIMEOUT,
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_data = signup_resp.json()
    assert "id" in signup_data, "Signup response missing user id"

    # 2. Obtain an access token for the newly registered user
    login_payload = {
        "grant_type": "password",
        "username": reg_email,
        "password": reg_password,
    }
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload,
        timeout=TIMEOUT,
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_data = login_resp.json()
    assert "access_token" in login_data, "Login response missing access_token"
    token = login_data["access_token"]

    # 3. Attempt to create a new user using the normal-user token
    new_email = random_email()
    new_password = random_password()
    create_payload = {"email": new_email, "password": new_password}
    headers = {"Authorization": f"Bearer {token}"}
    create_resp = requests.post(
        f"{BASE_URL}/api/v1/users/",
        json=create_payload,
        headers=headers,
        timeout=TIMEOUT,
    )

    # 4. Verify that the response status is 403 Forbidden
    assert (
        create_resp.status_code == 403
    ), f"Expected 403 Forbidden, got {create_resp.status_code}: {create_resp.text}"
    # Note: We do not assert the response body content as it is not part of the
    # documented requirement. The test focuses solely on the status code.
