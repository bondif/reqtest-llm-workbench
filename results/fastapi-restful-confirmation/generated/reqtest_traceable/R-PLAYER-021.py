import random
import string
import uuid

import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def _random_squad_number() -> int:
    """Generate a random squad number unlikely to collide with existing data."""
    return random.randint(10000, 99999)


def _random_name() -> str:
    """Generate a random string for names."""
    return "".join(random.choices(string.ascii_letters, k=8))


@pytest.fixture
def create_player():
    """Create a player and return its data."""
    squad_number = _random_squad_number()
    payload = {
        "firstName": _random_name(),
        "lastName": _random_name(),
        "squadNumber": squad_number,
        "position": "Midfielder",
    }
    response = requests.post(
        f"{BASE_URL}/players/",
        json=payload,
        timeout=TIMEOUT,
    )
    assert response.status_code == 201, f"Player creation failed: {response.text}"
    data = response.json()
    # Ensure the returned squad number matches the one we sent
    assert data["squadNumber"] == squad_number
    return data


def test_delete_player_removes_row(create_player):
    """
    The system shall remove the row from the players table so GET returns 404 afterwards.
    """
    player_id = create_player["id"]
    squad_number = create_player["squadNumber"]

    # Delete the player by squad number
    delete_resp = requests.delete(
        f"{BASE_URL}/players/squadnumber/{squad_number}",
        timeout=TIMEOUT,
    )
    assert delete_resp.status_code == 204, f"Delete failed: {delete_resp.text}"

    # GET by squad number should now return 404
    get_by_squad_resp = requests.get(
        f"{BASE_URL}/players/squadnumber/{squad_number}",
        timeout=TIMEOUT,
    )
    # The OpenAPI spec does not document a 404 for this endpoint, but the requirement
    # explicitly states that a GET should return 404 after deletion. This test will
    # fail if the service returns 200 or any other status code.
    assert get_by_squad_resp.status_code == 404, (
        f"Expected 404 after deletion, got {get_by_squad_resp.status_code}: "
        f"{get_by_squad_resp.text}"
    )

    # GET by ID should also return 404
    get_by_id_resp = requests.get(
        f"{BASE_URL}/players/{player_id}",
        timeout=TIMEOUT,
    )
    # Same note as above regarding the spec not documenting 404 for this endpoint.
    assert get_by_id_resp.status_code == 404, (
        f"Expected 404 after deletion, got {get_by_id_resp.status_code}: "
        f"{get_by_id_resp.text}"
    )
