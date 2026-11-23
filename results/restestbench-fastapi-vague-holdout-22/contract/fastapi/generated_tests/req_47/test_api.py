import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
SIGNUP_ENDPOINT = f"{BASE_URL}/api/v1/users/signup"

@pytest.mark.timeout(30)
def test_signup_rejects_seven_char_password():
    """
    Test that user registration rejects passwords with exactly 7 characters.
    The OpenAPI spec documents a 422 Validation Error for this case.
    """
    # Generate a unique email for this test run
    unique_email = f"test_{uuid.uuid4().hex}@example.com"

    # Password with exactly 7 characters
    password = "abcdefg"

    payload = {
        "email": unique_email,
        "password": password,
    }

    response = requests.post(
        SIGNUP_ENDPOINT,
        json=payload,
        headers={"Content-Type": "application/json"},
        timeout=20,
    )

    # The service should reject the request with a 422 status code
    assert response.status_code == 422, (
        f"Expected status 422 for 7-char password, got {response.status_code}"
    )

    # Optional: ensure the response contains an error detail
    try:
        data = response.json()
    except ValueError:
        pytest.fail("Response is not valid JSON")

    assert isinstance(data, dict), "Response JSON should be an object"
    assert "detail" in data, "Response JSON should contain a 'detail' field for validation errors"
