import random
import string

import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def _random_squad_number() -> int:
    """Generate a random squad number unlikely to collide with existing ones."""
    return random.randint(1000, 9999)

def _random_name(length: int = 8) -> str:
    """Generate a random alphabetic string."""
    return "".join(random.choices(string.ascii_letters, k=length))

@pytest.fixture
def created_players():
    """
    Create two distinct players for testing GET /players.
    The fixture yields the list of created player representations and
    ensures cleanup after the test.
    """
    players = []
    for _ in range(2):
        squad = _random_squad_number()
        payload = {
            "firstName": _random_name(),
            "lastName": _random_name(),
            "squadNumber": squad,
            "position": "Midfielder",
        }
        r = requests.post(f"{BASE_URL}/players/", json=payload, timeout=20)
        assert r.status_code == 201, f"POST /players failed with status {r.status_code}"
        players.append(r.json())

    yield players

    # Cleanup: delete the created players
    for p in players:
        squad = p["squadNumber"]
        r = requests.delete(f"{BASE_URL}/players/squadnumber/{squad}", timeout=20)
        assert r.status_code == 204, f"DELETE /players/squadnumber/{squad} failed with status {r.status_code}"


def test_get_players_returns_array():
    """
    Verify that GET /players returns a JSON array and each element
    contains the required fields as defined by PlayerResponseModel.
    """
    r = requests.get(f"{BASE_URL}/players/", timeout=20)
    assert r.status_code == 200, f"GET /players returned unexpected status {r.status_code}"
    data = r.json()
    assert isinstance(data, list), "Response is not a JSON array"

    required_keys = {"id", "firstName", "lastName", "squadNumber", "position"}
    for item in data:
        assert isinstance(item, dict), "Array element is not a JSON object"
        assert required_keys.issubset(item.keys()), f"Missing required keys in item: {item}"


def test_get_players_includes_created_players(created_players):
    """
    Verify that GET /players includes all players that were created
    during the test. This confirms that the endpoint returns the full
    collection of players in the database.
    """
    r = requests.get(f"{BASE_URL}/players/", timeout=20)
    assert r.status_code == 200, f"GET /players returned unexpected status {r.status_code}"
    data = r.json()
    assert isinstance(data, list), "Response is not a JSON array"

    created_squads = {p["squadNumber"] for p in created_players}
    found_squads = {item["squadNumber"] for item in data if item["squadNumber"] in created_squads}
    assert created_squads == found_squads, (
        f"Created players not found in GET /players response. "
        f"Expected squads: {created_squads}, found: {found_squads}"
    )
    # Note: The spec does not define ordering or additional players; we only assert presence of created ones.
