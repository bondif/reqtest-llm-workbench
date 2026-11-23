import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_user_registration_rejects_invalid_email():
    """
    Test that the user registration endpoint rejects an invalid email format.
    The OpenAPI spec defines a 422 Validation Error response for this case.
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": "not-an-email",  # intentionally invalid email
        "password": "Password123!"
    }

    response = requests.post(url, json=payload, timeout=20)

    # The service must return a 422 status code for an invalid email format.
    assert response.status_code == 422, (
        f"Expected status code 422 for invalid email, got {response.status_code}"
    )

    # Optional: ensure the response contains some error detail (common in FastAPI)
    try:
        data = response.json()
    except ValueError:
        pytest.fail("Response body is not valid JSON")

    # The exact structure of the error payload is not specified in the spec,
    # but a key such as 'detail' or 'errors' is typical. We check for at least one.
    assert any(key in data for key in ("detail", "errors")), (
        "Expected validation error details in response JSON"
    )
