import pytest
import requests
import random

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20

def test_player_update_persistence():
    """
    Verify that updating a player via PUT persists the changes so that a subsequent
    GET by squad number returns the updated data.
    """
    # Generate a unique squad number to avoid clashes with existing data
    squad_number = random.randint(10000, 99999)

    # Create a new player
    create_payload = {
        "firstName": "TestFirst",
        "lastName": "TestLast",
        "squadNumber": squad_number,
        "position": "Midfielder"
    }
    create_resp = requests.post(
        f"{BASE_URL}/players/",
        json=create_payload,
        timeout=TIMEOUT
    )
    assert create_resp.status_code == 201, f"Expected 201 Created, got {create_resp.status_code}"
    created = create_resp.json()
    assert "id" in created, "Response missing 'id'"
    assert created["squadNumber"] == squad_number, "Created squadNumber mismatch"
    player_id = created["id"]

    # Update the player's details
    update_payload = {
        "firstName": "UpdatedFirst",
        "lastName": "UpdatedLast",
        "squadNumber": squad_number,
        "position": "Defender"
    }
    update_resp = requests.put(
        f"{BASE_URL}/players/squadnumber/{squad_number}",
        json=update_payload,
        timeout=TIMEOUT
    )
    assert update_resp.status_code == 204, f"Expected 204 No Content on update, got {update_resp.status_code}"

    # Retrieve the player by squad number and verify the update persisted
    get_resp = requests.get(
        f"{BASE_URL}/players/squadnumber/{squad_number}",
        timeout=TIMEOUT
    )
    assert get_resp.status_code == 200, f"Expected 200 OK on get, got {get_resp.status_code}"
    fetched = get_resp.json()
    assert fetched["id"] == player_id, "Fetched id does not match created id"
    assert fetched["squadNumber"] == squad_number, "Fetched squadNumber does not match"
    assert fetched["firstName"] == update_payload["firstName"], "firstName not updated"
    assert fetched
