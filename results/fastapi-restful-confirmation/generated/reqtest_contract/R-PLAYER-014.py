import pytest
import requests
import random

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

def test_delete_player_returns_204():
    """
    Test that deleting a player by squad number returns HTTP 204.
    """
    # Create a unique squad number for the test player
    # Using a random integer ensures uniqueness across test runs.
    squad_number = random.randint(1000, 9999)

    # 1. Create a new player
    create_payload = {
        "firstName": "Test",
        "lastName": "Player",
        "squadNumber": squad_number,
        "position": "Forward"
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
    # The delete response should have no content
    assert delete_resp.content == b"", "Expected empty body on 204 response"

    # 3. (Optional) Verify that the player is no longer retrievable
    # This is not explicitly required by the specification, but it confirms deletion.
    get_resp = requests.get(
        f"{BASE_URL}/players/squadnumber/{squad_number}",
        timeout=TIMEOUT
    )
    assert get_resp.status_code == 404, f"Expected 404 Not Found after deletion, got {get_resp.status_code}"
    # The body may be empty or contain an error message; we don't assert its content.
