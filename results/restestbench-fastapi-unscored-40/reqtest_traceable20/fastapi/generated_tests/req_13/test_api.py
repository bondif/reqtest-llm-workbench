import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def register_user(email: str, password: str, full_name: str = None):
    """Register a new user via the signup endpoint."""
    payload = {"email": email, "password": password}
    if full_name:
        payload["full_name"] = full_name
    response = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=payload,
        timeout=TIMEOUT,
    )
    return response


def login_access_token(username: str, password: str):
    """Attempt to obtain an access token via the login endpoint."""
    data = {
        "grant_type": "password",
        "username": username,
        "password": password,
    }
    response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=data,
        timeout=TIMEOUT,
    )
    return response


@pytest.mark.parametrize(
    "password",
    [
        "wrongpassword",  # intentionally incorrect
    ],
)
def test_login_incorrect_password(password):
    """
    Register a new user, then attempt to obtain an access token with an incorrect password.
    Verify that the response status code is 400 and the detail message is 'Incorrect email or password'.
    """
    # Generate a unique email for this test run
    unique_email = f"test-{uuid.uuid4()}@example.com"
    user_password = "CorrectPass123"

    # Register the user
    reg_resp = register_user(unique_email, user_password, full_name="Test User")
    assert reg_resp.status_code == 200, f"Unexpected status code on signup: {reg_resp.status_code}"
    reg_json = reg_resp.json()
    assert "email" in reg_json, "Signup response missing 'email'"
    assert "id" in reg_json, "Signup response missing 'id'"

    # Attempt to login with incorrect password
    login_resp = login_access_token(unique_email, password)
    # The specification does not document a 400 response for incorrect credentials,
    # but the requirement explicitly expects a 400 status code.
    # If the implementation returns a different status code (e.g., 401), this test will fail.
    assert login_resp.status_code == 400, (
        f"Expected status code 400 for incorrect credentials, got {login_resp.status_code}"
    )
    login_json = login_resp.json()
    # The API should return a JSON body with a 'detail' field containing the error message.
    assert "detail" in login_json, "Login response missing 'detail' field"
    assert login_json["detail"] == "Incorrect email or password", (
        f"Unexpected error detail: {login_json['detail']}"
    )
    # Ensure no access token is returned
    assert "access_token" not in login_json, "Access token should not be present on failed login"
    assert "token_type" not in login_json, "Token type should not be present on failed login"
    # Uncertainty: Some implementations might return 401 instead of 400 for authentication failures.
    # The test is written to enforce the requirement's expectation of a 400 response.
