import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_post_players_invalid_id_type():
    """
    The system shall respond with HTTP 422 when POST /players/ receives an id that is not an integer.
    """
    url = f"{BASE_URL}/players/"
    payload = {
        "firstName": "John",
        "lastName": "Doe",
        "squadNumber": 10,
        "position": "Forward",
        "id": "not-an-integer"  # id is intentionally a non-integer value
    }

    response = requests.post(url, json=payload, timeout=20)

    # Assert that the response status code is 422 Unprocessable Entity
    assert response.status_code == 422, f"Expected 422, got {response.status_code}"

    # The 422 response should contain a JSON body with a 'detail' field
    try:
        data = response.json()
    except ValueError:
        pytest.fail("Response body is not valid JSON")

    assert isinstance(data, dict), "Response JSON is not a dictionary"
    assert "detail" in data, "Response JSON does not contain 'detail' key"

    # Optional: ensure that the detail includes information about the 'id' field
    # (this is not strictly required by the spec, but helps confirm the cause of the error)
    detail = data["detail"]
    assert isinstance(detail, list), "'detail' should be a list"
    id_error_found = any(
        isinstance(item, dict) and item.get("loc") == ["body", "id"] for item in detail
    )
    assert id_error_found, "No validation error reported for the 'id' field"
