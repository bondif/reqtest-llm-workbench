import uuid
import random
import string
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds per request to avoid hanging


def random_email() -> str:
    """Generate a unique email address for testing."""
    return f"{uuid.uuid4()}@example.com"


def random_password(length: int = 8) -> str:
    """Generate a random lowercase password."""
    return "".join(random.choices(string.ascii_lowercase, k=length))


@pytest.mark.timeout(TIMEOUT)
def test_normal_user_cannot_create_user():
    """
    Test that a normal user, after registering and obtaining an access token,
    cannot create a new user via the protected create user endpoint.
    The expected response status code is 403 Forbidden.
    """

    # Step 1: Register a new normal user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    user_email = random_email()
    user_password = random_password()
    signup_payload = {"email": user_email, "password": user_password}
    signup_resp = requests.post(
        signup_url,
        json=signup_payload,
        timeout=TIMEOUT,
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_data = signup_resp.json()
    assert signup_data.get("email") == user_email, "Returned email does not match"

    # Step 2: Obtain an access token using the newly created credentials
    token_url = f"{BASE_URL}/api/v1/login/access-token"
    token_payload = {"username": user_email, "password": user_password}
    token_resp = requests.post(
        token_url,
        data=token_payload,
        timeout=TIMEOUT,
    )
    assert token_resp.status_code == 200, f"Token request failed: {token_resp.text}"
    token_data = token_resp.json()
    access_token = token_data.get("access_token")
    assert access_token, "No access token received"

    # Step 3: Attempt to create a new user using the protected endpoint
    # The spec requires 'full_name' in the request body; the requirement omitted it,
    # so we provide a placeholder value to satisfy the schema.
    create_user_url = f"{BASE_URL}/api/v1/private/users/"
    new_user_email = random_email()
    new_user_password = random_password()
    create_payload = {
        "email": new_user_email,
        "password": new_user_password,
        "full_name": "Test User",  # required by the OpenAPI spec
    }
    headers = {"Authorization": f"Bearer {access_token}"}
    create_resp = requests.post(
        create_user_url,
        json=create_payload,
        headers=headers,
        timeout=TIMEOUT,
    )

    # The requirement explicitly expects a 403 Forbidden response
    assert create_resp.status_code == 403, (
        f"Expected 403 Forbidden, got {create_resp.status_code}: {create_resp.text}"
    )
    # Optionally, we could check the response body for an error message, but the
    # requirement only specifies the status code.
