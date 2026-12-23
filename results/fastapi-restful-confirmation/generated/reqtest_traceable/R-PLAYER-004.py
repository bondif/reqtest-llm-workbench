import random
import time

import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


@pytest.fixture
def unique_player_data():
    """Generate unique player data for testing."""
    squad_number = random.randint(1000, 9999)
    return {
        "firstName": f"TestFirst{int(time.time())}",
        "lastName": f"TestLast{int(time.time())}",
        "squadNumber": squad_number,
        "position": "Midfielder",
    }


def test_get_player_by_squad_number(unique_player_data):
    """
    Test that the system returns the correct player when queried by squad number.
    """
    # Create a new player
    create_resp = requests.post(
        f"{BASE_URL}/players/",
        json=unique_player_data,
        timeout=TIMEOUT,
    )
    assert create_resp.status_code == 201, f"Player creation failed: {create_resp.text}"
    created_player = create_resp.json()
    squad_number = unique_player_data["squadNumber"]

    try:
        # Retrieve the player by squad number
        get_resp = requests.get(
            f"{BASE_URL}/players/squadnumber/{squad_number}",
            timeout=TIMEOUT,
        )
        assert get_resp.status_code == 200, f"GET failed: {get_resp.text}"
        retrieved_player = get_resp.json()

        # Assert that the retrieved player matches the created one
        assert retrieved_player["id"] == created_player["id"], "Player ID mismatch"
        assert retrieved_player["firstName"] == unique_player_data["firstName"], "First name mismatch"
        assert retrieved_player["lastName"] == unique_player_data["lastName"], "Last name mismatch"
        assert retrieved_player["squadNumber"] == squad_number, "Squad number mismatch"
        assert retrieved_player["position"] == unique_player_data["position"], "Position mismatch"
    finally:
        # Clean up: delete the created player
        delete_resp = requests.delete(
            f"{BASE_URL}/players/squadnumber/{squad_number}",
            timeout=TIMEOUT,
        )
        assert delete_resp.status_code == 204, f"Cleanup delete failed: {delete_resp.text}"
