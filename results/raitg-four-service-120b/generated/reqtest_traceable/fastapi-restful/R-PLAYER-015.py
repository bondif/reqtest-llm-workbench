import uuid

import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_delete_nonexistent_player_returns_404():
    """
    The system shall respond with HTTP 404 on DELETE for a non-existent playerId.
    """
    # Uncertainty: the exact endpoint path for deleting a player is assumed to be /players/{playerId}
    # based on typical REST conventions.
    non_existent_player_id = str(uuid.uuid4())
    url = f"{BASE_URL}/players/{non_existent_player_id}"

    response = requests.delete(url, timeout=TIMEOUT)

    assert response.status_code == 404, f"Expected 404 for non-existent playerId, got {response.status_code}"
