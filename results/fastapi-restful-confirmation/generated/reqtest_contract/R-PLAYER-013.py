import uuid
import random
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

def create_player(first_name, last_name, squad_number, position):
    """Create a player via POST /players/ and return the JSON response."""
    payload = {
        "firstName": first_name,
        "lastName": last_name,
        "squadNumber": squad_number,
        "position": position,
    }
    response = requests.post(
        f"{BASE_URL}/players/",
        json=payload,
        timeout=TIMEOUT,
    )
    response.raise_for_status()
    return response.json()

def delete_player_by_squad_number(squad_number):
    """Delete a player via DELETE /players/squadnumber/{squad_number}."""
    try:
        requests.delete(
            f"{BASE_URL}/players/squadnumber/{squad_number}",
            timeout=TIMEOUT,
        )
    except requests.HTTPError:
        # Ignore errors such as 404 Not Found during cleanup
        pass

@pytest.mark.timeout(TIMEOUT)
def test_update_squad_number_collision_returns_409():
    """
    The system shall respond with HTTP 409 when the updated squadNumber collides
    with another player's squadNumber.
    """
    # Create two distinct players
    player1 = create_player(
        first_name=str(uuid.uuid4()),
        last_name=str(uuid.uuid4()),
        squad_number=10,
        position="Forward",
    )
    player2 = create_player(
        first_name=str(uuid.uuid4()),
        last_name=str(uuid.uuid4()),
        squad_number=20,
        position="Midfielder",
    )

    # Attempt to update player1's squadNumber to player2's squadNumber (collision)
    update_payload = {
        "firstName": player1["firstName"],
        "lastName": player1["lastName"],
        "squadNumber": player2["squadNumber"],  # colliding value
        "position": player1["position"],
    }
    response = requests.put(
        f"{BASE_URL}/players/squadnumber/{player1['squadNumber']}",
        json=update_payload,
        timeout=TIMEOUT,
    )

    # Assert that the service returns HTTP 409 Conflict
    assert response.status_code == 409, (
        f"Expected status code 409 for squad number collision, "
        f"got {response.status_code} with body: {response.text}"
    )

    # Cleanup: delete both players (ignore errors if already deleted)
    delete_player_by_squad_number(player1["squadNumber"])
    delete_player_by_squad_number(player2["squadNumber"])
