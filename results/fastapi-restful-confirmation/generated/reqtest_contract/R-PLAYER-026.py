import uuid
import random
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_players_endpoints_return_json_content_type():
    """
    Verify that all /players endpoints that return a body respond with
    Content-Type: application/json.
    """
    # Create unique test data
    unique_suffix = uuid.uuid4().hex[:8]
    player_data = {
        "firstName": f"TestFirst{unique_suffix}",
        "lastName": f"TestLast{unique_suffix}",
        "squadNumber": random.randint(1000, 9999),
        "position": "Midfielder",
    }

    # 1. POST /players/ - create a new player
    post_resp = requests.post(
        f"{BASE_URL}/players/",
        json=player_data,
        timeout=TIMEOUT,
    )
    assert 200 <= post_resp.status_code < 300, f"POST /players/ failed with status {post_resp.status_code}"
    assert post_resp.headers.get("Content-Type", "").startswith(
        "application/json"
    ), f"POST /players/ returned non-JSON Content-Type: {post_resp.headers.get('Content-Type')}"
    created_player = post_resp.json()
    player_id = created_player["id"]
    squad_number = created_player["squadNumber"]

    try:
        # 2. GET /players/ - retrieve all players
        get_all_resp = requests.get(
            f"{BASE_URL}/players/",
            timeout=TIMEOUT,
        )
        assert 200 <= get_all_resp.status_code < 300, f"GET /players/ failed with status {get_all_resp.status_code}"
        assert get_all_resp.headers.get("Content-Type", "").startswith(
            "application/json"
        ), f"GET /players/ returned non-JSON Content-Type: {get_all_resp.headers.get('Content-Type')}"

        # 3. GET /players/{player_id} - retrieve the created player by UUID
        get_by_id_resp = requests.get(
            f"{BASE_URL}/players/{player_id}",
            timeout=TIMEOUT,
        )
        assert 200 <= get_by_id_resp.status_code < 300, f"GET /players/{{player_id}} failed with status {get_by_id_resp.status_code}"
        assert get_by_id_resp.headers.get("Content-Type", "").startswith(
            "application/json"
        ), f"GET /players/{{player_id}} returned non-JSON Content-Type: {get_by_id_resp.headers.get('Content-Type')}"

        # 4. GET /players/squadnumber/{squad_number} - retrieve the created player by squad number
        get_by_squad_resp = requests.get(
            f"{BASE_URL}/players/squadnumber/{squad_number}",
            timeout=TIMEOUT,
        )
        assert 200 <= get_by_squad_resp.status_code < 300, f"GET /players/squadnumber/{{squad_number}} failed with status {get_by_squad_resp.status_code}"
        assert get_by_squad_resp.headers.get("Content-Type", "").startswith(
            "application/json"
        ), f"GET /players/squadnumber/{{squad_number}} returned non-JSON Content-Type: {get_by_squad_resp.headers.get('Content-Type')}"

    finally:
        # Clean up: delete the created player
        delete_resp = requests.delete(
            f"{BASE_URL}/players/squadnumber/{squad_number}",
            timeout=TIMEOUT,
        )
        # DELETE returns 204 No Content; we don't care about Content-Type here
        assert delete_resp.status_code == 204, f"DELETE /players/squadnumber/{{squad_number}} failed with status {delete_resp.status_code}"
