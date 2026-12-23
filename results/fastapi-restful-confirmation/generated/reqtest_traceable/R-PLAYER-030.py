import random
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def create_player(squad_number: int):
    """Create a player with the given squad number and return the response."""
    payload = {
        "firstName": "Test",
        "lastName": "Player",
        "squadNumber": squad_number,
        "position": "Forward"
    }
    return requests.post(
        f"{BASE_URL}/players/",
        json=payload,
        timeout=20
    )

def delete_player(squad_number: int):
    """Delete a player by squad number and return the response."""
    return requests.delete(
        f"{BASE_URL}/players/squadnumber/{squad_number}",
        timeout=20
    )

@pytest.mark.timeout(30)
def test_delete_second_time_returns_404():
    """
    Test that the system returns HTTP 404 on the second and subsequent DELETE calls
    for the same playerId (squad number).
    """
    # Use a unique squad number to avoid collisions with existing data.
    squad_number = random.randint(100000, 999999)

    # Create the player first.
    create_resp = create_player(squad_number)
    assert create_resp.status_code == 201, f"Player creation failed: {create_resp.text}"

    # First DELETE should succeed with 204 No Content.
    first_delete_resp = delete_player(squad_number)
    assert first_delete_resp.status_code == 204, f"First delete failed: {first_delete_resp.text}"

    # Second DELETE should return 404 Not Found as per requirement.
    second_delete_resp = delete_player(squad_number)
    assert second_delete_resp.status_code == 404, (
        f"Second delete did not return 404 as expected: {second_delete_resp.text}"
    )
    # Note: The OpenAPI spec does not document a 404 response for DELETE, but the
    # requirement explicitly states that the system must return 404 on subsequent
    # deletes. This test verifies that behavior.
