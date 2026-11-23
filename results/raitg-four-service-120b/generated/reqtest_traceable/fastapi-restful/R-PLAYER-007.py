import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def _post_player(player_id: str, payload: dict) -> requests.Response:
    """
    Helper to POST a player to the service.
    """
    url = f"{BASE_URL}/players/"
    # Include the ID in the payload; adjust according to service expectations.
    data = payload.copy()
    data["id"] = player_id
    return requests.post(url, json=data, timeout=TIMEOUT)


def test_post_players_conflict_on_duplicate_id():
    """
    The system shall respond with HTTP 409 Conflict when POST /players/ is called
    with an ID that already exists.
    """
    # Generate a unique player ID for this test run.
    player_id = str(uuid.uuid4())

    # Minimal valid payload for creating a player.
    # The exact required fields are unknown (OpenAPI spec is empty), so we
    # include only the ID and a placeholder name. Adjust as needed for the
    # actual service implementation.
    payload = {
        "name": "Test Player"
    }

    # First creation should succeed (any 2xx is acceptable per requirement).
    first_resp = _post_player(player_id, payload)
    assert 200 <= first_resp.status_code < 300, (
        f"Expected first POST to succeed with a 2xx status, got {first_resp.status_code}"
    )

    # Second creation with the same ID must return 409 Conflict.
    second_resp = _post_player(player_id, payload)
    assert second_resp.status_code == 409, (
        f"Expected 409 Conflict when creating a duplicate player ID, got {second_resp.status_code}"
    )
