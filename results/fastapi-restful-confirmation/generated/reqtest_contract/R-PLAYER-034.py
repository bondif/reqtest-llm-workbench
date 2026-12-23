import random
import time
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

def test_player_response_includes_position():
    """
    Verify that every player response includes the 'position' field.
    This test covers:
      1. POST /players/ to create a new player.
      2. GET /players/{player_id} to retrieve the created player.
      3. GET /players/squadnumber/{squad_number} to retrieve by squad number.
      4. GET /players/ to retrieve all players and ensure each contains 'position'.
    """
    # Generate a unique squad number using current timestamp to avoid collisions.
    unique_squad = int(time.time() * 1000) % 1000000
    # Minimal required payload for creating a player.
    payload = {
        "firstName": "Test",
        "lastName": "User",
        "squadNumber": unique_squad,
        "position": "Forward"  # position is a string; using a simple value.
    }

    # 1. Create a new player.
    create_resp = requests.post(
        f"{BASE_URL}/players/",
        json=payload,
        timeout=TIMEOUT
    )
    assert create_resp.status_code == 201, f"Expected 201 Created, got {create_resp.status_code}"
    create_data = create_resp.json()
    # The response must include the 'position' field.
    assert "position" in create_data, "Response from POST /players/ missing 'position' field"

    player_id = create_data["id"]

    try:
        # 2. Retrieve the player by ID.
        get_by_id_resp = requests.get(
            f"{BASE_URL}/players/{player_id}",
            timeout=TIMEOUT
        )
        assert get_by_id_resp.status_code == 200, f"Expected 200 OK, got {get_by_id_resp.status_code}"
        get_by_id_data = get_by_id_resp.json()
        assert "position" in get_by_id_data, "Response from GET /players/{id} missing 'position' field"

        # 3. Retrieve the player by squad number.
        get_by_squad_resp = requests.get(
            f"{BASE_URL}/players/squadnumber/{unique_squad}",
            timeout=TIMEOUT
        )
        assert get_by_squad_resp.status_code == 200, f"Expected 200 OK, got {get_by_squad_resp.status_code}"
        get_by_squad_data = get_by_squad_resp.json()
        assert "position" in get_by_squad_data, "Response from GET /players/squadnumber/{squad_number} missing 'position' field"

        # 4. Retrieve all players and ensure each contains 'position'.
        get_all_resp = requests.get(
            f"{BASE_URL}/players/",
            timeout=TIMEOUT
        )
        assert get_all_resp.status_code == 200, f"Expected 200 OK, got {get_all_resp.status_code}"
        all_players = get_all_resp.json()
        # all_players is expected to be a list of player objects.
        assert isinstance(all_players, list), "GET /players/ did not return a list"
        for player in all_players:
            assert "position" in player, "Player object in GET /players/ missing 'position' field"

    finally:
        # Clean up: delete the created player to avoid test data accumulation.
        delete_resp = requests.delete(
            f"{BASE_URL}/players/squadnumber/{unique_squad}",
            timeout=TIMEOUT
        )
        # Deletion may succeed with 204 or fail if the player was already removed; ignore errors.
        if delete_resp.status_code not in (204, 404):
            pytest.fail(f"Cleanup failed: DELETE returned {delete_resp.status_code}")
