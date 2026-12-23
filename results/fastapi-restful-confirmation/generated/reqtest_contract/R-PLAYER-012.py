import time
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_put_nonexistent_player_returns_404():
    """
    Verify that a PUT request to a non-existent squad number returns HTTP 404.
    The test creates a player, deletes it, and then attempts to update it.
    """

    # 1. Create a new player with a unique squad number
    unique_squad_number = int(time.time())
    create_payload = {
        "firstName": "Test",
        "lastName": "User",
        "squadNumber": unique_squad_number,
        "position": "Midfielder",
    }
    create_resp = requests.post(
        f"{BASE_URL}/players/",
        json=create_payload,
        timeout=TIMEOUT,
    )
    assert create_resp.status_code == 201, f"Expected 201 Created, got {create_resp.status_code}"
    created_player = create_resp.json()
    assert created_player.get("squadNumber") == unique_squad_number

    # 2. Delete the player we just created
    delete_resp = requests.delete(
        f"{BASE_URL}/players/squadnumber/{unique_squad_number}",
        timeout=TIMEOUT,
    )
    assert delete_resp.status_code == 204, f"Expected 204 No Content on delete, got {delete_resp.status_code}"

    # 3. Attempt to update the deleted (now non-existent) player
    update_payload = {
        "firstName": "Updated",
        "lastName": "User",
        "squadNumber": unique_squad_number,
        "position": "Forward",
    }
    update_resp = requests.put(
        f"{BASE_URL}/players/squadnumber/{unique_squad_number}",
        json=update_payload,
        timeout=TIMEOUT,
    )
    # The requirement specifies that the system should respond with HTTP 404
    assert update_resp.status_code == 404, f"Expected 404 Not Found, got {update_resp.status_code}"
    # Optionally, verify that the response body indicates a not found error
    # (the exact structure is not specified in the spec, so we only check status code)
