import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_invalid_date_of_birth_returns_422():
    """
    The system shall respond with HTTP 422 when dateOfBirth cannot be parsed as ISO-8601 date.
    """
    payload = {
        "firstName": "John",
        "lastName": "Doe",
        "squadNumber": 99,
        "position": "Forward",
        "dateOfBirth": "not-a-date"  # intentionally invalid ISO-8601 string
    }

    response = requests.post(f"{BASE_URL}/players/", json=payload, timeout=20)

    assert response.status_code == 422, (
        f"Expected status code 422 for invalid dateOfBirth, "
        f"but got {response.status_code}. Response body: {response.text}"
    )
    # Optional: verify that the response contains a validation error detail
    try:
        data = response.json()
        assert "detail" in data, "Response JSON should contain a 'detail' field for validation errors."
    except ValueError:
        pytest.fail("Response body is not valid JSON.")
