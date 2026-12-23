import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_post_players_with_non_integer_id_returns_422():
    """
    The system shall respond with HTTP 422 when POST /players/ receives an id that is not an integer.
    """
    # The OpenAPI schema for POST /players/ does not declare an 'id' field, but the requirement
    # explicitly states that a non-integer id should trigger a 422 response.  We therefore
    # include an 'id' key with a non-integer value to exercise this behavior.
    payload = {
        "firstName": "Test",
        "lastName": "User",
        "squadNumber": 99,
        "position": "Forward",
        "id": "not-an-integer"  # intentionally non-integer to trigger validation error
    }

    response = requests.post(
        f"{BASE_URL}/players/",
        json=payload,
        timeout=20,
        headers={"Content-Type": "application/json"}
    )

    assert response.status_code == 422, (
        f"Expected status code 422 for non-integer id, got {response.status_code}. "
        f"Response body: {response.text}"
    )
