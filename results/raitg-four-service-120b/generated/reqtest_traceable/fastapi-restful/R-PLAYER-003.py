import uuid

import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def generate_nonexistent_player_id() -> str:
    """
    Generate a player ID that is highly unlikely to exist.
    Using a UUID ensures uniqueness across test runs.
    """
    return str(uuid.uuid4())


def test_get_nonexistent_player_returns_404():
    """
    Verify that requesting a player that does not exist returns HTTP 404.
    """
    player_id = generate_nonexistent_player_id()
    url = f"{BASE_URL}/players/{player_id}"
    response = requests.get(url, timeout=TIMEOUT)

    # Requirement: system shall return HTTP 404 when no player exists for the given ID.
    assert response.status_code == 404, f"Expected 404 for nonexistent player, got {response.status_code}"
    
    # Note: The OpenAPI specification is empty, so no further assertions about response body are made.
