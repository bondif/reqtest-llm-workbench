import random
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def _random_squad_number() -> int:
    """Generate a random squad number for test isolation."""
    return random.randint(1, 9999)

def _create_player(squad_number: int) -> requests.Response:
    """Send a POST request to create a player with the given squad number."""
    payload = {
        "firstName": "Test",
        "lastName": "Player",
        "squadNumber": squad_number,
        "position": "Midfielder",
    }
    return requests.post(f"{BASE_URL}/players/", json=payload, timeout=20)

@pytest.fixture
def existing_player_squad() -> int:
    """
    Create a player that will be used to test duplicate creation.
    The fixture returns the squad number of the created player.
    """
    squad = _random_squad_number()
    resp = _create_player(squad)
    assert resp.status_code == 201, f"Setup failed: expected 201, got {resp.status_code}"
    return squad

def test_post_duplicate_player_returns_conflict(existing_player_squad: int):
    """
    The system shall respond with HTTP 409 Conflict when POST /players/ is called
    with an ID that already exists.

    The OpenAPI spec does not expose an 'id' field in the request body; the
    unique identifier for a player is the 'squadNumber'.  Therefore this test
    attempts to create a second player with the same squad number, which
    should trigger the conflict response.
    """
    resp = _create_player(existing_player_squad)
    assert resp.status_code == 409, (
        f"Expected 409 Conflict for duplicate squad number, "
        f"got {resp.status_code}"
    )
