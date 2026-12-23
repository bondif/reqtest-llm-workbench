import random
import uuid

import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def _create_player(squad_number: int, first_name: str, last_name: str, position: str):
    """Helper to create a player and return the response."""
    payload = {
        "firstName": first_name,
        "lastName": last_name,
        "squadNumber": squad_number,
        "position": position,
    }
    return requests.post(
        f"{BASE_URL}/players/",
        json=payload,
        timeout=TIMEOUT,
    )


def _delete_player_by_squad_number(squad_number: int):
    """Helper to delete a player by squad number."""
    return requests.delete(
        f"{BASE_URL}/players/squadnumber/{squad_number}",
        timeout=TIMEOUT,
    )


@pytest.fixture
def unique_squad_number():
    """Generate a squad number that is unlikely to collide with existing data."""
    # Use a large range to reduce collision probability.
    return random.randint(100000, 999999)


def test_duplicate_squad_number_conflict(unique_squad_number):
    """
    The system shall respond with HTTP 409 Conflict when the squadNumber in a new
    player already belongs to another player.
    """
    # Prepare unique player data
    first_name = f"TestFirst{uuid.uuid4()}"
    last_name = f"TestLast{uuid.uuid4()}"
    position = "Forward"

    # Create the first player
    response_first = _create_player(
        squad_number=unique_squad_number,
        first_name=first_name,
        last_name=last_name,
        position=position,
    )
    assert response_first.status_code == 201, (
        f"Expected 201 Created for first player, got {response_first.status_code}"
    )

    try:
        # Attempt to create a second player with the same squad number
        response_duplicate = _create_player(
            squad_number=unique_squad_number,
            first_name=f"Another{uuid.uuid4()}",
            last_name=f"Another{uuid.uuid4()}",
            position="Midfielder",
        )
        # The service must return 409 Conflict for duplicate squad numbers
        assert response_duplicate.status_code == 409, (
            f"Expected 409 Conflict for duplicate squad number, got "
            f"{response_duplicate.status_code}"
        )
    finally:
        # Clean up: delete the initially created player
        delete_resp = _delete_player_by_squad_number(unique_squad_number)
        assert delete_resp.status_code == 204, (
            f"Cleanup failed: expected 204 No Content, got {delete_resp.status_code}"
        )
        # If the delete fails, the test will still report the failure above.
