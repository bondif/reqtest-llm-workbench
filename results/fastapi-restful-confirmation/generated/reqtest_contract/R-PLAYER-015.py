import random
import string
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

def _random_string(length=8):
    return "".join(random.choices(string.ascii_letters, k=length))

def test_delete_nonexistent_player_returns_404():
    """
    Verify that deleting a player that does not exist returns HTTP 404.
    The test creates a unique player, deletes it, and then attempts to delete it again.
    """
    # Generate a unique squad number unlikely to collide with existing data
    squad_number = random.randint(1_000_000, 2_000_000)

    # Create a new player with the unique squad number
    create_payload = {
        "firstName": _random_string(),
        "lastName": _random_string(),
        "squadNumber": squad_number,
        "position": "Midfielder"
    }
    create_resp = requests.post(
        f"{BASE_URL}/players/",
        json=create_payload,
        timeout=TIMEOUT
    )
    # The POST operation should succeed with status code 201
    assert create_resp.status_code == 201, f"Expected 201 Created, got {create_resp.status_code}"

    # Delete the newly created player
    delete_resp = requests.delete(
        f"{BASE_URL}/players/squadnumber/{squad_number}",
        timeout=TIMEOUT
    )
    # The DELETE operation should succeed with status code 204
    assert delete_resp.status_code == 204, f"Expected 204 No Content, got {delete_resp.status_code}"

    # Attempt to delete the same player again; it should now be non-existent
    delete_again_resp = requests.delete(
        f"{BASE_URL}/players/squadnumber/{squad_number}",
        timeout=TIMEOUT
    )
    # The system must respond with HTTP 404 for a non-existent playerId
    assert delete_again_resp.status_code == 404, (
        f"Expected 404 Not Found for non-existent player, got {delete_again_resp.status_code}"
    )
