import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_get_players_returns_json_array():
    """
    The system shall respond to GET /players with a JSON array of all players in the database.
    """
    url = f"{BASE_URL}/players"
    response = requests.get(url, timeout=TIMEOUT)

    # Assert that the response has a successful 2xx status code (any documented success code is acceptable)
    assert 200 <= response.status_code < 300, f"Unexpected status code: {response.status_code}"

    # Assert that the response Content-Type indicates JSON (allowing charset variations)
    content_type = response.headers.get("Content-Type", "")
    assert "application/json" in content_type.lower(), f"Unexpected Content-Type: {content_type}"

    # Parse the JSON payload
    try:
        data = response.json()
    except ValueError as e:
        pytest.fail(f"Response body is not valid JSON: {e}")

    # Assert that the payload is a JSON array (Python list)
    assert isinstance(data, list), f"Expected JSON array (list), got {type(data).__name__}"

    # Uncertainty: the exact contents of the array are not specified in the requirement,
    # so we only verify that it is an array. Further structural checks would require
    # additional specifications about player objects.
