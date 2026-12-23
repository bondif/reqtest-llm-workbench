import uuid
import random
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds per request


def test_squad_number_included_in_all_player_responses():
    """
    Verify that the squadNumber field is present in every response body under /players/.
    """
    # Create unique test data
    unique_id = uuid.uuid4().hex
    first_name = f"TestFirstName{unique_id}"
    last_name = f"TestLastName{unique_id}"
    # Use a random squad number; assume no collision in test environment
    squad_number = random.randint(1, 9999)
    position = "Forward"

    # 1. POST /players/ to create a new player
    create_payload = {
        "firstName": first_name,
        "lastName": last_name,
        "squadNumber": squad_number,
        "position": position,
    }
    create_resp = requests.post(
        f"{BASE_URL}/players/",
        json=create_payload,
        timeout=TIMEOUT,
    )
    assert create_resp.status_code == 201, f"POST /players/ failed: {create_resp.status_code}"
    create_json = create_resp.json()
    assert "squadNumber" in create_json, "POST response missing squadNumber field"
    assert create_json["squadNumber"] == squad_number, "POST response squadNumber mismatch"
    player_id = create_json["id"]

    try:
        # 2. GET /players/{player_id}
        get_by_id_resp = requests.get(
            f"{BASE_URL}/players/{player_id}",
            timeout=TIMEOUT,
        )
        assert get_by_id_resp.status_code == 200, f"GET by ID failed: {get_by_id_resp.status_code}"
        get_by_id_json = get_by_id_resp.json()
        assert "squadNumber" in get_by_id_json, "GET by ID response missing squadNumber field"
        assert get_by_id_json["squadNumber"] == squad_number, "GET by ID squadNumber mismatch"

        # 3. GET /players/squadnumber/{squad_number}
        get_by_squad_resp = requests.get(
            f"{BASE_URL}/players/squadnumber/{squad_number}",
            timeout=TIMEOUT,
        )
        assert get_by_squad_resp.status_code == 200, f"GET by squad number failed: {get_by_squad_resp.status_code}"
        get_by_squad_json = get_by_squad_resp.json()
        assert "squadNumber" in get_by_squad_json, "GET by squad number response missing squadNumber field"
        assert get_by_squad_json["squadNumber"] == squad_number, "GET by squad number squadNumber mismatch"

        # 4. GET /players/ (all players)
        get_all_resp = requests.get(
            f"{BASE_URL}/players/",
            timeout=TIMEOUT,
        )
        assert get_all_resp.status_code == 200, f"GET all players failed: {get_all_resp.status_code}"
        get_all_json = get_all_resp.json()
        assert isinstance(get_all_json, list), "GET all players response is not a list"

        # Verify that every player in the list includes squadNumber
        for player in get_all_json:
            assert "squadNumber" in player, "Player in GET all missing squadNumber field"

        # Verify that the created player is present in the list
        found = any(p.get("id") == player_id for p in get_all_json)
        assert found, "Created player not found in GET all response"

    finally:
        # Clean up: delete the created player
        delete_resp = requests.delete(
            f"{BASE_URL}/players/squadnumber/{squad_number}",
            timeout=TIMEOUT,
        )
        # 204 No Content is expected; ignore if already deleted
        assert delete_resp.status_code in (204, 404), f"DELETE failed: {delete_resp.status_code}"
        # If DELETE returned 404, the player was already removed; that's acceptable for cleanup
        # No further assertions needed for cleanup
        pass
