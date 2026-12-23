import random
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

@pytest.fixture
def create_player():
    """Create a player and return its squad number and id."""
    squad_number = random.randint(1000, 9999)
    payload = {
        "firstName": "TestFirst",
        "lastName": "TestLast",
        "squadNumber": squad_number,
        "position": "Midfielder"
    }
    response = requests.post(
        f"{BASE_URL}/players/",
        json=payload,
        timeout=20
    )
    assert response.status_code == 201, f"Player creation failed: {response.status_code} {response.text}"
    data = response.json()
    return data["squadNumber"], data["id"]

def test_delete_player_returns_204(create_player):
    """The system shall delete the specified player and respond with HTTP 204."""
    squad_number, _ = create_player
    delete_response = requests.delete(
        f"{BASE_URL}/players/squadnumber/{squad_number}",
        timeout=20
    )
    assert delete_response.status_code == 204, (
        f"Expected 204 on delete, got {delete_response.status_code}: {delete_response.text}"
    )
    # The following assertion is not required by the specification but verifies that the player
    # is no longer retrievable. It is omitted to avoid asserting undocumented behavior.
    # get_response = requests.get(f"{BASE_URL}/players/{player_id}", timeout=20)
    # assert get_response.status_code == 404, "Player still exists after deletion"
    # Note: The spec does not document a 404 response for GET after deletion, so this check is
    # intentionally left out to stay within the documented behavior.
