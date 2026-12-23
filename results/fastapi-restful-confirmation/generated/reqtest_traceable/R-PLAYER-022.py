import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_create_player_with_empty_firstname_returns_422():
    """
    The system shall respond with HTTP 422 when the Player payload contains an empty firstName.
    """
    payload = {
        "firstName": "",          # empty firstName triggers validation error
        "lastName": "Doe",
        "squadNumber": 10,
        "position": "Forward"
    }

    response = requests.post(f"{BASE_URL}/players/", json=payload, timeout=20)

    # The OpenAPI spec documents 422 as the response for validation failures.
    assert response.status_code == 422, f"Expected status 422, got {response.status_code}"

    # The response body should be a JSON object containing a 'detail' field
    # as defined by the HTTPValidationError schema.
    json_resp = response.json()
    assert isinstance(json_resp, dict), "Response should be a JSON object"
    assert "detail" in json_resp, "Response JSON should contain 'detail' key for validation errors"
    assert isinstance(json_resp["detail"], list), "'detail' should be a list of validation errors"
