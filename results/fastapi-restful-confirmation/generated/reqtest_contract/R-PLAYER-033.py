import pytest
import requests
import random
import time

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

@pytest.mark.timeout(TIMEOUT)
def test_player_response_includes_first_and_last_name():
    """
    Test that the system includes `firstName` and `lastName` fields on every player response.
    This covers the creation and retrieval of a player.
    """
    # Unique squad number to avoid clashes with existing data
    squad_number = random.randint(1000, 9999)

    # Payload for creating a new player (only required fields per OpenAPI spec)
    # Note: firstName and lastName are simple strings; using straightforward values.
    payload = {
        "firstName": "John",
        "lastName": "Doe",
        "squadNumber": squad_number,
        "position": "Forward"
    }

    # Create a new player
    create_resp = requests.post(
        f"{BASE_URL}/players/",
        json=payload,
        timeout=TIMEOUT
    )
    assert create_resp.status_code == 201, f"Expected 201 Created, got {create_resp.status_code}"
    create_json = create_resp.json()
    # Assert that the response includes the required fields
    assert "firstName" in create_json, "Response missing 'firstName' field"
    assert "lastName" in create_json, "Response missing 'lastName' field"
    assert create_json["firstName"] == payload["firstName"], "firstName value mismatch"
    assert create_json["lastName"] == payload["lastName"], "lastName value mismatch"

    # Retrieve the player by UUID
    player_id = create_json["id"]
    get_resp = requests.get(
        f"{BASE_URL}/players/{player_id}",
        timeout=TIMEOUT
    )
    assert get_resp.status_code == 200, f"Expected 200 OK, got {get_resp.status_code}"
    get_json = get_resp.json()
    # Assert that the response includes the required fields
    assert "firstName" in get_json, "GET response missing 'firstName' field"
    assert "lastName" in get_json, "GET response missing 'lastName' field"
    assert get_json["firstName"] == payload["firstName"], "GET firstName value mismatch"
    assert get_json["lastName"] == payload["lastName"], "GET lastName value mismatch"

    # Retrieve the player by squad number
    squad_resp = requests.get(
        f"{BASE_URL}/players/squadnumber/{squad_number}",
        timeout=TIMEOUT
    )
    assert squad_resp.status_code == 200, f"Expected 200 OK, got {squad_resp.status_code}"
    squad_json = squad_resp.json()
    # Assert that the response includes the required fields
    assert "firstName" in squad_json, "Squad GET response missing 'firstName' field"
    assert "lastName" in squad_json, "Squad GET response missing 'lastName' field"
    assert squad_json["firstName"] == payload["firstName"], "Squad GET firstName value mismatch"
    assert squad_json["lastName"] == payload["lastName"], "Squad GET lastName value mismatch"
