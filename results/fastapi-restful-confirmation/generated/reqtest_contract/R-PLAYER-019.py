import uuid
import random
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_create_and_retrieve_player():
    """
    Verify that a newly created player is persisted and can be retrieved
    via the GET endpoints.
    """
    # Generate unique test data
    squad_number = random.randint(1, 9999)
    first_name = f"TestFirstName{uuid.uuid4().hex[:6]}"
    last_name = f"TestLastName{uuid.uuid4().hex[:6]}"
    position = "Midfielder"

    # Create a new player
    payload = {
        "firstName": first_name,
        "lastName": last_name,
        "squadNumber": squad_number,
        "position": position,
    }
    create_resp = requests.post(
        f"{BASE_URL}/players/",
        json=payload,
        timeout=TIMEOUT,
    )
    assert create_resp.status_code == 201, f"Expected 201, got {create_resp.status_code}"
    created_player = create_resp.json()
    assert "id" in created_player, "Response missing 'id' field"

    player_id = created_player["id"]

    # Retrieve all players and confirm the new player is present
    all_resp = requests.get(
        f"{BASE_URL}/players/",
        timeout=TIMEOUT,
    )
    assert all_resp.status_code == 200, f"Expected 200, got {all_resp.status_code}"
    all_players = all_resp.json()
    assert isinstance(all_players, list), "Expected a list of players"
    assert any(p.get("id") == player_id for p in all_players), "New player not found in list"

    # Retrieve the player by ID and confirm details match
    get_resp = requests.get(
        f"{BASE_URL}/players/{player_id}",
        timeout=TIMEOUT,
    )
    assert get_resp.status_code == 200, f"Expected 200, got {get_resp.status_code}"
    retrieved_player = get_resp.json()
    assert retrieved_player.get("id") == player_id, "ID mismatch"
    assert retrieved_player.get("firstName") == first_name, "First name mismatch"
    assert retrieved_player.get("lastName") == last_name, "Last name mismatch"
    assert retrieved_player.get("squadNumber") == squad_number, "Squad number mismatch"
    assert retrieved_player.get("position") == position, "Position mismatch"

    # Clean up: delete the test player to avoid polluting the database
    # (optional, but helps keep the test environment consistent)
    delete_resp = requests.delete(
        f"{BASE_URL}/players/squadnumber/{squad_number}",
        timeout=TIMEOUT,
    )
    assert delete_resp.status_code == 204, f"Expected 204 on delete, got {delete_resp.status_code}"
    # Note: If the delete operation fails, the test data may remain in the database.
    # This could affect subsequent tests that rely on a clean state.
