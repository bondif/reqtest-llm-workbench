import random
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def _create_player(squad_number: int) -> requests.Response:
    """Create a player with the given squad number."""
    payload = {
        "firstName": "Test",
        "lastName": "User",
        "squadNumber": squad_number,
        "position": "Midfielder",
    }
    return requests.post(
        f"{BASE_URL}/players/",
        json=payload,
        timeout=TIMEOUT,
    )


def _delete_player(squad_number: int) -> requests.Response:
    """Delete the player with the given squad number."""
    return requests.delete(
        f"{BASE_URL}/players/squadnumber/{squad_number}",
        timeout=TIMEOUT,
    )


def _get_player_by_squad_number(squad_number: int) -> requests.Response:
    """Retrieve a player by squad number."""
    return requests.get(
        f"{BASE_URL}/players/squadnumber/{squad_number}",
        timeout=TIMEOUT,
    )


def _generate_unique_squad_number(max_attempts: int = 5) -> int:
    """Generate a squad number that does not already exist in the system."""
    for _ in range(max_attempts):
        squad_number = random.randint(1000000, 9999999)
        # Try to create a player with this squad number
        response = _create_player(squad_number)
        if response.status_code == 201:
            # Successfully created; return the number
            return squad_number
        elif response.status_code == 409:
            # Conflict: number already exists; try another
            continue
        else:
            # Unexpected status; raise an exception to fail the test
            response.raise_for_status()
    raise RuntimeError("Unable to generate a unique squad number after multiple attempts.")


@pytest.mark.timeout(TIMEOUT)
def test_get_player_by_squad_number_not_found():
    """
    The system shall return HTTP 404 when no player has the requested squad number.
    """
    # Step 1: Create a player with a unique squad number
    squad_number = _generate_unique_squad_number()

    # Step 2: Delete the player to ensure no player exists with that squad number
    delete_resp = _delete_player(squad_number)
    assert delete_resp.status_code == 204, f"Expected 204 on delete, got {delete_resp.status_code}"

    # Step 3: Attempt to retrieve the player by squad number
    get_resp = _get_player_by_squad_number(squad_number)

    # Assert that the response is 404 Not Found
    assert get_resp.status_code == 404, f"Expected 404 when squad number {squad_number} does not exist, got {get_resp.status_code}"
    # Optionally, verify that the response body contains a detail message (not required by
