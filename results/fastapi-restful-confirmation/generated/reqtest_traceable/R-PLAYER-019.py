import uuid
import random
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def generate_unique_player_data():
    """Generate a unique player payload for testing."""
    # Use a random squad number to avoid collisions
    squad_number = random.randint(10000, 99999)
    return {
        "firstName": "TestFirst",
        "lastName": "TestLast",
        "squadNumber": squad_number,
        "position": "Midfielder",
        # Optional fields can be omitted
    }


@pytest.mark.timeout(TIMEOUT)
def test_create_and_retrieve_player():
    """
    Test that a newly created player is committed to the database
    and can be retrieved via subsequent GET requests.
    """
    # Create a unique player
    payload = generate_unique_player_data()
    create_resp = requests.post(
        f"{BASE_URL}/players/",
        json=payload,
        timeout=TIMEOUT,
    )
    assert create_resp.status_code == 201, f"Expected 201 Created, got {create_resp.status_code}"
    created_player = create_resp.json()
    # Ensure the response contains an id and matches the payload
    assert "id" in created_player, "Response missing 'id'"
    assert created_player["firstName"] == payload["firstName"]
    assert created_player["lastName"] == payload["lastName"]
    assert created_player["squadNumber"] == payload["squadNumber"]
    assert created_player["position"] == payload["position"]

    player_id = created_player["id"]
    squad_number = payload["squadNumber"]

    try:
        # Retrieve all players and verify the new player is present
        all_resp = requests.get(
            f"{BASE_URL}/players/",
            timeout=TIMEOUT,
        )
        assert all_resp.status_code == 200, f"Expected 200 OK, got {all_resp.status_code}"
        all_players = all_resp.json()
        # Find the player by id
        found = next((p for p in all_players if p["id"] == player_id), None)
        assert found is not None, "Created player not found in GET /players/ response"
        # Verify that the retrieved player matches the created data
        assert found["firstName"] == payload["firstName"]
        assert found["lastName"] == payload["lastName"]
        assert found["squadNumber"] == payload["squadNumber"]
        assert found["position"] == payload["position"]

        # Retrieve the player by its UUID
        by_id_resp = requests.get(
            f"{BASE_URL}/players/{player_id}",
            timeout=TIMEOUT,
        )
        assert by_id_resp.status_code == 200, f"Expected 200 OK, got {by_id_resp.status_code}"
        by_id_player = by_id_resp.json()
        assert by_id_player["id"] == player_id
        assert by_id_player["firstName"] == payload["firstName"]
        assert by_id_player["lastName"] == payload["lastName"]
        assert by_id_player["squadNumber"] == payload["squadNumber"]
        assert by_id_player["position"] == payload["position"]

    finally:
        # Clean up: delete the created player to keep the test environment stable
        delete_resp = requests.delete(
            f"{BASE_URL}/players/squadnumber/{squad_number}",
            timeout=TIMEOUT,
        )
        # The API may return 204 No Content on successful deletion
        assert delete_resp.status_code == 204, f"Cleanup failed, expected 204, got {delete_resp.status_code}"
        # If the player was not found, the test environment may already be clean
        # (e.g., if the test was run multiple times with the same squad number).
        # In that case, a 404 is acceptable.
        if delete_resp.status_code == 404:
            pass  # No action needed
        # No further assertions needed for cleanup.
