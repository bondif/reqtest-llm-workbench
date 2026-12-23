import time
import random
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

def test_delete_player_removes_row_and_get_returns_404():
    """
    Test that deleting a player by squad number removes the row from the
    players table so that subsequent GET by squad number returns 404.
    """
    # Create a unique squad number using the current timestamp
    squad_number = int(time.time() * 1000) % 1000000

    # 1. Create a new player
    create_payload = {
        "firstName": "Test",
        "lastName": "Player",
        "squadNumber": squad_number,
        "position": "Midfielder"
    }
    create_resp = requests.post(
        f"{BASE_URL}/players/",
        json=create_payload,
        timeout=TIMEOUT
    )
    assert create_resp.status_code == 201, f"Expected 201 Created, got {create_resp.status_code}"
    # The response should contain the created player's data
    created_player = create_resp.json()
    assert created_player.get("squadNumber") == squad_number, "Squad number mismatch in created player"

    # 2. Delete the player by squad number
    delete_resp = requests.delete(
        f"{BASE_URL}/players/squadnumber/{squad_number}",
        timeout=TIMEOUT
    )
    assert delete_resp.status_code == 204, f"Expected 204 No Content on delete, got {delete_resp.status_code}"

    # 3. Verify that GET by squad number now returns 404
    get_resp = requests.get(
        f"{BASE_URL}/players/squadnumber/{squad_number}",
        timeout=TIMEOUT
    )
    assert get_resp.status_code == 404, f"Expected 404 Not Found after deletion, got {get_resp.status_code}"
    # Optionally, check that the response body indicates not found (if the API provides such a message)
    # This is not required by the specification, so we do not assert on the body content.
