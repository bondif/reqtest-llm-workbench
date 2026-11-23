import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
SIGNUP_ENDPOINT = f"{BASE_URL}/api/v1/users/signup"

@pytest.fixture
def unique_email():
    """Generate a unique email address for testing."""
    return f"testuser_{uuid.uuid4().hex}@example.com"

def test_register_duplicate_email(unique_email):
    """
    Ensure that registering a user with an existing email gets rejected.
    According to the OpenAPI spec, the /api/v1/users/signup endpoint
    should return a 422 Validation Error when attempting to create a user
    with an email that already exists.
    """
    payload = {
        "email": unique_email,
        "password": "Password123",
        "full_name": "Test User"
    }

    # First registration should succeed
    response_first = requests.post(
        SIGNUP_ENDPOINT,
        json=payload,
        timeout=20
    )
    assert response_first.status_code == 200, (
        f"Expected first registration to succeed with status 200, "
        f"got {response_first.status_code} and body {response_first.text}"
    )

    # Second registration with the same email should be rejected
    response_second = requests.post(
        SIGNUP_ENDPOINT,
        json=payload,
        timeout=20
    )
    assert response_second.status_code == 422, (
        f"Expected duplicate registration to be rejected with status 422, "
        f"got {response_second.status_code} and body {response_second.text}"
    )
    # Optional: verify that the response contains validation details
    try:
        error_detail = response_second.json().get("detail")
        assert isinstance(error_detail, list), (
            f"Expected 'detail' to be a list of validation errors, got {error_detail}"
        )
    except ValueError:
        pytest.fail(f"Response body is not valid JSON: {response_second.text}")
