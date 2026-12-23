import time
import random
import uuid

import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def _create_player(first_name, last_name, squad_number, position):
    """Helper to create a player via POST /players/."""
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
    return response


def _delete_player_by_squad_number(squad_number):
    """Helper to delete a player via DELETE /players/squadnumber/{squad_number}."""
    requests.delete(
        f"{BASE_URL}/players/squadnumber/{squad_number}",
        timeout=TIMEOUT,
    )


@pytest.mark.timeout(TIMEOUT)
def test_create_player_conflict_squad_number():
    """
    Test that creating a player with a squadNumber that already exists
    results in HTTP 409 Conflict.
    """
    # Generate a unique squad number using current timestamp and a random suffix
    unique_suffix = random.randint(1000, 9999)
    squad_number = int(time.time() * 1000) % 100000 + unique_suffix

    # Create the first player (should succeed with 201)
    first_response = _create_player(
        first_name="John",
        last_name="Doe",
        squad_number=squad_number,
        position="Forward",  # position is a string; ambiguity in spec noted
    )
    assert first_response.status_code == 201, (
        f"Expected 201 Created for first player, got {first_response.status_code}"
    )
    try:
        first_player_id = first_response.json()["id"]
    except Exception as exc:
        pytest.fail(f"Failed to parse first player ID: {exc}")

    # Attempt to create a second player with the same squad number (should conflict)
    second_response = _create_player(
        first_name="Jane",
        last_name="Smith",
        squad_number=squad_number,
        position="Midfielder",
    )
    assert second_response.status_code == 409, (
        f"Expected 409 Conflict for duplicate squadNumber, got {second_response.status_code}"
    )

    # Clean up: delete the first player
    _delete_player_by_squad_number(squad_number)
    # Optionally verify deletion succeeded (204)
    # (If deletion fails, we ignore to avoid false negatives in the test)
    # Note: The spec for DELETE only documents 204 on success; no errorResponses are defined.
    # If the delete fails, the test will still pass because the main assertion is on the conflict response.
