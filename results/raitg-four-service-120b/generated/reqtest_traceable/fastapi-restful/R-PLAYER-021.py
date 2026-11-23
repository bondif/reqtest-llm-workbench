import uuid

import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


@pytest.fixture
def created_player():
    """
    Create a player that can be deleted in the test.

    The OpenAPI specification does not document a player‑creation endpoint,
    but the requirement assumes that a player row exists that can be removed.
    This fixture uses a conventional POST /players endpoint; if the service
    does not provide it, the test will fail earlier (which is acceptable
    because the requirement cannot be exercised without a player to delete).
    """
    player_data = {"name": f"testplayer-{uuid.uuid4()}"}
    # Uncertainty: the exact request payload and response format are not documented.
    # We assume the service returns JSON with an 'id' field identifying the new player.
    resp = requests.post(f"{BASE_URL}/players", json=player_data, timeout=TIMEOUT)
    resp.raise_for_status()
    player_id = resp.json().get("id")
    if not player_id:
        raise RuntimeError("Created player response does not contain an 'id' field")
    yield player_id
    # Cleanup: attempt to delete the player if it still exists.
    try:
        requests.delete(f"{BASE_URL}/players/{player_id}", timeout=TIMEOUT)
    except Exception:
        pass


def test_delete_player_and_verify_not_found(created_player):
    """
    Verify that after deleting a player, a subsequent GET returns 404.

    Requirement: "The system shall remove the row from the players table so GET returns 404 afterwards."
    """
    player_id = created_player

    # Delete the player.
    # Uncertainty: the expected success status code is not documented; we accept any 2xx.
    delete_resp = requests.delete(f"{BASE_URL}/players/{player_id}", timeout=TIMEOUT)
    assert 200 <= delete_resp.status_code < 300, (
        f"Expected a successful 2xx response on DELETE, got {delete_resp.status_code}"
    )

    # Attempt to retrieve the deleted player.
    get_resp = requests.get(f"{BASE_URL}/players/{player_id}", timeout=TIMEOUT)

    # The requirement explicitly states that GET must return 404 after deletion.
    assert get_resp.status_code == 404, (
        f"Expected 404 after deleting player {player_id}, got {get_resp.status_code}"
    )
