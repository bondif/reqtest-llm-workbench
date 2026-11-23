import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"


def test_get_players_returns_empty_array_when_table_is_empty():
    """GET /players should return 200 and an empty JSON array when no players exist."""
    url = f"{BASE_URL}/players"
    response = requests.get(url, timeout=20)

    # The requirement specifies HTTP 200 for an empty table.
    assert response.status_code == 200, f"Expected status code 200, got {response.status_code}"

    # The response must be valid JSON.
    try:
        data = response.json()
    except ValueError as e:
        pytest.fail(f"Response is not valid JSON: {e}")

    # The JSON payload must be an array.
    assert isinstance(data, list), f"Expected JSON array, got {type(data)}"

    # When the table is empty, the array must be empty.
    assert data == [], f"Expected empty array, got {data}"
