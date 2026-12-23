import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def get_all_players():
    """Retrieve all players from the service."""
    response = requests.get(f"{BASE_URL}/players/", timeout=TIMEOUT)
    response.raise_for_status()
    return response.json()


def delete_player_by_squad_number(squad_number: int):
    """Delete a player identified by squad number."""
    response = requests.delete(
        f"{BASE_URL}/players/squadnumber/{squad_number}", timeout=TIMEOUT
    )
    # Accept 204 No Content as success; ignore 404 if already deleted
    if response.status_code not in (204, 404):
        response.raise_for_status()


@pytest.mark.timeout(TIMEOUT)
def test_get_players_empty_returns_200_and_empty_array():
    """
    The system shall respond to GET /players when the table is empty with HTTP 200
    and an empty JSON array.
    """
    # Ensure the table is empty by deleting any existing players
    existing_players = get_all_players()
    for player in existing_players:
        squad_number = player.get("squadNumber")
        if squad_number is not None:
            delete_player_by_squad_number(squad_number)

    # After cleanup, GET /players should return an empty array
    response = requests.get(f"{BASE_URL}/players/", timeout=TIMEOUT)
    assert response.status_code == 200, f"Expected status 200, got {response.status_code}"
    data = response.json()
    assert isinstance(data, list), f"Expected JSON array, got {type(data).__name__}"
    assert data == [], f"Expected empty array, got {data}"
    # The test will fail if the service returns a non-empty array or a non-200 status code.
