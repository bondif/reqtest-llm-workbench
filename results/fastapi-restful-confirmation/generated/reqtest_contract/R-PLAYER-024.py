import random
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_invalid_date_of_birth_returns_422():
    """
    The system shall respond with HTTP 422 when dateOfBirth cannot be parsed as ISO-8601 date.
    """
    # Prepare a request body that satisfies all required fields but contains an invalid dateOfBirth.
    # The OpenAPI spec requires firstName, lastName, squadNumber, and position.
    # dateOfBirth is optional but if provided must be a valid ISO-8601 string.
    # We intentionally provide an invalid date string to trigger validation failure.
    payload = {
        "firstName": "John",
        "lastName": "Doe",
        "squadNumber": random.randint(1000, 9999),  # unique enough for test purposes
        "position": "Forward",
        "dateOfBirth": "not-a-date"  # invalid ISO-8601 date
    }

    headers = {"Content-Type": "application/json"}

    response = requests.post(
        f"{BASE_URL}/players/",
        json=payload,
        headers=headers,
        timeout=20
    )

    # The service must return a 422 Unprocessable Entity status code for this validation error.
    assert response.status_code == 422, (
        f"Expected status code 422 for invalid dateOfBirth, got {response.status_code}. "
        f"Response body: {response.text}"
    )
