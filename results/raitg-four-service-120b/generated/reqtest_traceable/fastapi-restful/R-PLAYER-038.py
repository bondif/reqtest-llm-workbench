import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_put_players_without_body_returns_422():
    """
    The system shall respond with HTTP 422 when PUT /players/{playerId}
    is called without a request body.
    """
    # Use a sample playerId; the existence of this player is not specified,
    # but the requirement concerns the missing request body, not the resource state.
    player_id = "12345"
    url = f"{BASE_URL}/players/{player_id}"

    # Perform PUT without a body
    response = requests.put(url, timeout=TIMEOUT)

    # Assert that the response status code is 422 as required.
    assert response.status_code == 422, f"Expected status code 422, got {response.status_code}"
