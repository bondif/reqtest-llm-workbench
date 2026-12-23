import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_post_players_invalid_body_returns_422():
    """
    The system shall respond with HTTP 422 Unprocessable Entity when POST /players/
    receives a body that fails Player schema validation.
    """
    # Construct a request body that violates the PlayerRequestModel schema:
    # Missing the required 'position' field.
    invalid_payload = {
        "firstName": "John",
        "lastName": "Doe",
        "squadNumber": 10
        # 'position' is omitted intentionally
    }

    response = requests.post(
        f"{BASE_URL}/players/",
        json=invalid_payload,
        timeout=20
    )

    # Assert that the response status code is 422 Unprocessable Entity.
    assert response.status_code == 422, (
        f"Expected status code 422 for invalid payload, got {response.status_code}"
    )

    # Optional: Verify that the response contains a validation error detail.
    # This is typical for FastAPI but not strictly required by the specification.
    try:
        json_resp = response.json()
    except ValueError:
        pytest.fail("Response body is not valid JSON")

    assert "detail" in json_resp, (
        "Expected 'detail' key in validation error response, "
        f"got keys: {list(json_resp.keys())}"
    )
