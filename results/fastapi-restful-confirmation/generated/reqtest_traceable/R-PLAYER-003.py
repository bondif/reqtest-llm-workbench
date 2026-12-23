import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_get_player_not_found():
    # Create a new player with a unique squad number
    squad_number = 10000 + uuid.uuid4().int % 1000
    player_data = {
        "firstName": "Test",
        "lastName": "Player",
        "squadNumber": squad_number,
        "position": "Midfielder"
    }
    resp = requests.post(f"{BASE_URL}/players/", json=player_data, timeout=20)
    assert resp.status_code == 201, f"Expected 201 Created, got {resp.status_code}"
    player = resp.json()
    player_id = player["id"]

    # Delete the player by squad number
    del_resp = requests.delete(f"{BASE_URL}/players/squadnumber/{squad_number}", timeout=20)
    assert del_resp.status_code == 204, f"Expected 204 No Content on delete, got {del_resp.status_code}"

    # GET by ID should return 404
    get_resp = requests.get(f"{BASE_URL}/players/{player_id}", timeout=20)
    assert get_resp.status_code == 404, f"Expected 404 Not Found for non-existent player, got {get_resp.status_code}"
