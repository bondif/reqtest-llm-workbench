import random
import string
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def _random_int(min_value=1000, max_value=9999):
    return random.randint(min_value, max_value)


def _random_string(length=8):
    return "".join(random.choices(string.ascii_letters, k=length))


def create_player():
    """
    Create a new player with a unique squad number. Retries until a 201 response
    is received, which indicates the player was created successfully.
    """
    while True:
        squad_number = _random_int()
        payload = {
            "firstName": _random_string(),
            "lastName": _random_string(),
            "squadNumber": squad_number,
            "position": "Forward",
        }
        response = requests.post(
            f"{BASE_URL}/players/",
            json=payload,
            timeout=TIMEOUT,
        )
        if response.status_code == 201:
            return squad_number
        # If the squad number already exists, retry with a new one
        if response.status_code == 409:
            continue
        # For any other unexpected status, raise an exception to fail the test
        response.raise_for_status()


def delete_player(squad_number):
    """
    Delete a player by squad number. Returns the response object.
    """
    return requests.delete(
        f"{BASE_URL}/players/squadnumber/{squad_number}",
        timeout=TIMEOUT,
    )


@pytest.mark.timeout(TIMEOUT)
def test_delete_nonexistent_player_returns_404():
    """
    The system shall respond with HTTP 404 on DELETE for a non-existent playerId.
    This test creates a player, deletes it, and then attempts to delete it again.
    The second DELETE should return a 404 status code.
    """
    # Create a player to ensure we have a known squad number
    squad_number = create_player()

    # First DELETE should succeed with 204 (documented success code)
    first_delete_resp = delete_player(squad_number)
    assert first_delete_resp.status_code == 204, (
        f"Expected 204 on successful delete, got {first_delete_resp.status_code}"
    )

    # Second DELETE should target a non-existent player and return 404
    second_delete_resp = delete_player(squad_number)
    assert second_delete_resp.status_code == 404, (
        f"Expected 404 on delete of non-existent player, got {second_delete_resp.status_code}"
    )

    # Note: If the service returns a status other than 404 for a non-existent
    # player, this test will fail, indicating a defect in the implementation.
