import time
import random
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_delete_player_returns_404_on_second_call():
    """
    Test that the service responds with HTTP 404 on the second and subsequent DELETE calls
    for the same playerId (squad number).
    """
    # Create a unique squad number to avoid collisions with existing data
    unique_squad_number = random.randint(100000, 999999)

    # 1. Create a new player
    create_payload = {
        "firstName": "Test",
        "lastName": "Player",
        "squadNumber": unique_squad_number,
        "position": "Forward"
    }
    create_resp = requests.post(
        f"{BASE_URL}/players/",
        json=create_payload,
        timeout=TIMEOUT
    )
    assert create_resp.status_code == 201, f"Player creation failed: {create_resp.status_code} {create_resp.text}"
    created_player = create_resp.json()
    assert created_player.get("squadNumber") == unique_squad_number, "Returned squad number does not match request"

    # 2. Delete the player for the first time
    delete_resp_first = requests.delete(
        f"{BASE_URL}/players/squadnumber/{unique_squad_number}",
        timeout=TIMEOUT
    )
    assert delete_resp_first.status_code == 204, f"First delete did not return 204: {delete_resp_first.status_code} {delete_resp_first.text}"

    # 3. Delete the same player again; expect 404
    delete_resp_second = requests.delete(
        f"{BASE_URL}/players/squadnumber/{unique_squad_number}",
        timeout=TIMEOUT
    )
    assert delete_resp_second.status_code == 404, f"Second delete did not return 404: {delete_resp_second.status_code} {delete_resp_second.text}"
