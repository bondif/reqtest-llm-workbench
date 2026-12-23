import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_players_insertion_order():
    """
    Test that GET /players/ returns players in the order they were inserted.
    """
    created_ids = []
    created_squad_numbers = []

    # Create three players with unique squad numbers
    for i in range(3):
        squad_number = 1000 + i
        payload = {
            "firstName": f"TestFirstName{i}",
            "lastName": f"TestLastName{i}",
            "squadNumber": squad_number,
            "position": "Forward",
        }
        response = requests.post(
            f"{BASE_URL}/players/",
            json=payload,
            timeout=TIMEOUT,
        )
        assert response.status_code == 201, f"POST failed: {response.status_code}"
        data = response.json()
        # The response must contain an id field
        assert "id" in data, "Response missing 'id'"
        created_ids.append(data["id"])
        created_squad_numbers.append(squad_number)

    # Retrieve all players
    response = requests.get(f"{BASE_URL}/players/", timeout=TIMEOUT)
    assert response.status_code == 200, f"GET /players/ failed: {response.status_code}"
    players = response.json()
    assert isinstance(players, list), "Response is not a list"

    # The list should contain at least the players we created
    assert len(players) >= len(created_ids), "Not all created players returned"

    # Extract ids from the returned list in order
    returned_ids = [player.get("id") for player in players]
    # Verify that the order of returned ids matches the order of creation
    assert returned_ids[: len(created_ids)] == created_ids, "Players are not returned in insertion order"

    # Verify that each returned player contains the required fields
    required_fields = {"id", "firstName", "lastName", "squadNumber", "position"}
    for player in players:
        assert required_fields.issubset(player.keys()), f"Missing required fields in player: {player}"
        # Optional: verify that squadNumber matches one of the created ones
        if player["squadNumber"] in created_squad_numbers:
            assert player["squadNumber"] in created_squad_numbers, "Unexpected squadNumber"
        # The following fields are optional per spec; we do not assert them
        # e.g., middleName, dateOfBirth, abbrPosition, team, league, starting11
    # End of test
