import random
import string
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def random_int(min_value=1000, max_value=9999):
    return random.randint(min_value, max_value)

def random_string(length=8):
    return "".join(random.choices(string.ascii_letters, k=length))

@pytest.fixture
def create_player():
    """
    Create a new player and yield its data for testing.
    The fixture ensures cleanup by deleting the player after the test.
    """
    # Unique test data
    squad_number = random_int()
    payload = {
        "firstName": f"TestFirst{random_string()}",
        "lastName": f"TestLast{random_string()}",
        "squadNumber": squad_number,
        "position": "Midfielder",
        "middleName": None,
        "dateOfBirth": None,
        "abbrPosition": None,
        "team": None,
        "league": None,
        "starting11": None,
    }

    # POST to create player
    response = requests.post(
        f"{BASE_URL}/players/",
        json=payload,
        timeout=20,
    )
    assert response.status_code == 201, f"POST failed with status {response.status_code}"
    created = response.json()
    # Ensure required fields are present
    assert "id" in created, "Response missing 'id'"
    assert created["squadNumber"] == squad_number, "Squad number mismatch after creation"

    # Yield data for test
    yield {
        "id": created["id"],
        "squadNumber": squad_number,
        "original": payload,
        "updated": {
            "firstName": f"UpdatedFirst{random_string()}",
            "lastName": f"UpdatedLast{random_string()}",
            "squadNumber": squad_number,  # must match path
            "position": "Defender",
            "middleName": None,
            "dateOfBirth": None,
            "abbrPosition": None,
            "team": None,
            "league": None,
            "starting11": None,
        },
    }

    # Cleanup: delete the player
    del_response = requests.delete(
        f"{BASE_URL}/players/squadnumber/{squad_number}",
        timeout=20,
    )
    assert del_response.status_code == 204, f"DELETE failed with status {del_response.status_code}"


def test_player_update_reflects_in_get(create_player):
    """
    Test that updating a player writes to the database and subsequent GET calls
    return the updated data.
    """
    player_id = create_player["id"]
    squad_number = create_player["squadNumber"]
    updated_payload = create_player["updated"]

    # PUT to update the player
    put_response = requests.put(
        f"{BASE_URL}/players/squadnumber/{squad_number}",
        json=updated_payload,
        timeout=20,
    )
    assert put_response.status_code == 204, f"PUT failed with status {put_response.status_code}"

    # GET by ID
    get_by_id_response = requests.get(
        f"{BASE_URL}/players/{player_id}",
        timeout=20,
    )
    assert get_by_id_response.status_code == 200, f"GET by ID failed with status {get_by_id_response.status_code}"
    player_by_id = get_by_id_response.json()
    # Verify updated fields
    assert player_by_id["firstName"] == updated_payload["firstName"], "First name not updated in GET by ID"
    assert player_by_id["lastName"] == updated_payload["lastName"], "Last name not updated in GET by ID"
    assert player_by_id["position"] == updated_payload["position"], "Position not updated in GET by ID"
    assert player_by_id["squadNumber"] == squad_number, "Squad number changed after update"

    # GET by squad number
    get_by_squad_response = requests.get(
        f"{BASE_URL}/players/squadnumber/{squad_number}",
        timeout=20,
    )
    assert get_by_squad_response.status_code == 200, f"GET by squad number failed with status {get_by_squad_response.status_code}"
    player_by_squad = get_by_squad_response.json()
    # Verify updated fields
    assert player_by_squad["firstName"] == updated_payload["firstName"], "First name not updated in GET by squad number"
    assert player_by_squad["lastName"] == updated_payload["lastName"], "Last name not updated in GET by squad number"
    assert player_by_squad["position"] == updated_payload["position"], "Position not updated in GET by squad number"
    assert player_by_squad["squadNumber"] == squad_number, "Squad number changed after update"

    # GET all players
    get_all_response = requests.get(
        f"{BASE_URL}/players/",
        timeout=20,
    )
    assert get_all_response.status_code == 200, f"GET all failed with status {get_all_response.status_code}"
    all_players = get_all_response.json()
    # Ensure the updated player is present in the list
    found = any(p["id"] == player_id for p in all_players)
    assert found, "Updated player not found in GET all response"

    # Note: The test does not assert behavior beyond the documented API responses.
    # Any additional behavior is outside the scope of the requirement.
