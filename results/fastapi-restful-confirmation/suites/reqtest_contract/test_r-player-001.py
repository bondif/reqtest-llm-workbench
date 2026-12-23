import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_get_all_players_returns_json_array():
    """
    The system shall respond to GET /players with a JSON array of all players in the database.
    """
    url = f"{BASE_URL}/players/"
    response = requests.get(url, timeout=TIMEOUT)

    # The operation documents a 200 OK success response.
    assert response.status_code == 200, f"Expected status 200, got {response.status_code}"

    try:
        data = response.json()
    except ValueError:
        pytest.fail("Response is not valid JSON")

    # The response should be a JSON array.
    assert isinstance(data, list), f"Expected a list, got {type(data).__name__}"

    # Each element in the array should be an object (dict) with the required fields.
    required_keys = {"id", "firstName", "lastName", "squadNumber", "position"}
    for idx, item in enumerate(data):
        assert isinstance(item, dict), f"Item at index {idx} is not a dict"
        missing = required_keys - item.keys()
        assert not missing, f"Item at index {idx} is missing keys: {missing}"
        # Optional: check types of required fields
        assert isinstance(item["id"], str), f"id at index {idx} is not a string"
        assert isinstance(item["firstName"], str), f"firstName at index {idx} is not a string"
        assert isinstance(item["lastName"], str), f"lastName at index {idx} is not a string"
        assert isinstance(item["squadNumber"], int), f"squadNumber at index {idx} is not an int"
        assert isinstance(item["position"], str), f"position at index {idx} is not a string"
"""
Note: The OpenAPI specification does not describe the exact format of the 'id' field beyond
being a string with UUID format. The test only verifies that it is a string, which is
sufficient to detect a defect where the field is omitted or of an incorrect type.
"""
