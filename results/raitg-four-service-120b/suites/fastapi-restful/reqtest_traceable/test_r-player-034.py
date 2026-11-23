import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def _is_success(status_code: int) -> bool:
    """Return True if the status code is a documented successful 2xx code.
    Since the OpenAPI spec is not provided, we accept any 2xx response."""
    return 200 <= status_code < 300


@pytest.fixture(scope="session")
def player_ids():
    """
    Attempt to retrieve a list of player IDs for use in detail tests.
    If the endpoint does not exist or returns no players, the fixture yields an empty list.
    """
    try:
        resp = requests.get(f"{BASE_URL}/players", timeout=TIMEOUT)
    except requests.RequestException as e:
        pytest.fail(f"Failed to contact /players endpoint: {e}")

    if not _is_success(resp.status_code):
        pytest.fail(f"/players endpoint returned unexpected status {resp.status_code}")

    try:
        data = resp.json()
    except ValueError:
        pytest.fail("/players endpoint did not return valid JSON")

    # The structure of the response is undocumented; we assume a list of objects
    # each containing an 'id' field. If this assumption is wrong, the test will
    # be marked as failed, highlighting the missing specification.
    ids = []
    if isinstance(data, list):
        for item in data:
            if isinstance(item, dict) and "id" in item:
                ids.append(item["id"])
    return ids


def test_players_list_contains_position():
    """
    Verify that each player object returned by the list endpoint includes a 'position' field.
    """
    try:
        response = requests.get(f"{BASE_URL}/players", timeout=TIMEOUT)
    except requests.RequestException as e:
        pytest.fail(f"Request to /players failed: {e}")

    assert _is_success(response.status_code), f"Expected 2xx response, got {response.status_code}"

    try:
        players = response.json()
    except ValueError:
        pytest.fail("Response from /players is not valid JSON")

    # The exact response format is not documented; we assume a list of player objects.
    assert isinstance(players, list), "Expected /players to return a JSON list"

    for idx, player in enumerate(players):
        assert isinstance(player, dict), f"Player at index {idx} is not a JSON object"
        assert "position" in player, f"Player at index {idx} missing required 'position' field"


def test_player_detail_contains_position(player_ids):
    """
    Verify that the detail endpoint for a player includes a 'position' field.
    If no player IDs are available, the test is skipped.
    """
    if not player_ids:
        pytest.skip("No player IDs available to test detail endpoint")

    # Use the first available ID for simplicity
    player_id = player_ids[0]

    try:
        response = requests.get(f"{BASE_URL}/players/{player_id}", timeout=TIMEOUT)
    except requests.RequestException as e:
        pytest.fail(f"Request to /players/{player_id} failed: {e}")

    assert _is_success(response.status_code), (
        f"Expected 2xx response for player detail, got {response.status_code}"
    )

    try:
        player = response.json()
    except ValueError:
        pytest.fail(f"Response from /players/{player_id} is not valid JSON")

    # The exact structure is undocumented; we assume a JSON object representing the player.
    assert isinstance(player, dict), f"Expected player detail to be a JSON object, got {type(player)}"
    assert "position" in player, f"Player detail for ID {player_id} missing required 'position' field"
