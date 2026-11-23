import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_players_responses_include_squadNumber():
    """
    Requirement: The system shall include the squadNumber field on every response body under /players/.
    This test verifies that each player object returned by GET /players/ contains the 'squadNumber' key.
    """
    url = f"{BASE_URL}/players/"
    response = requests.get(url, timeout=TIMEOUT)

    # Accept any documented successful 2xx status code.
    # Since the OpenAPI spec is empty, we conservatively accept any 2xx response.
    assert 200 <= response.status_code < 300, f"Unexpected status code: {response.status_code}"

    # Attempt to parse JSON; if parsing fails, the test cannot proceed.
    try:
        data = response.json()
    except ValueError as e:
        pytest.fail(f"Response is not valid JSON: {e}")

    # The shape of the response body is not documented.
    # Common patterns are a list of player objects or an object with a 'results' key.
    # We handle both possibilities.

    # If the top-level JSON is a list, treat it as the collection of players.
    if isinstance(data, list):
        players = data
    # If the top-level JSON is a dict, look for common container keys.
    elif isinstance(data, dict):
        # Uncertainty: exact container key is not specified in the requirement.
        # Try common keys; if none match, fall back to treating the dict itself as a single player.
        possible_keys = ["results", "players", "items"]
        for key in possible_keys:
            if key in data and isinstance(data[key], list):
                players = data[key]
                break
        else:
            # Assume the dict itself represents a single player object.
            players = [data]
    else:
        pytest.fail(f"Unexpected JSON structure: {type(data)}")

    # Assert that each player object includes the 'squadNumber' field.
    for idx, player in enumerate(players):
        assert isinstance(player, dict), f"Player at index {idx} is not a JSON object"
        assert "squadNumber" in player, f"'squadNumber' missing in player object at index {idx}: {player}"
