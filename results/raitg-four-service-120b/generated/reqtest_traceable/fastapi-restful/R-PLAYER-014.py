import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

@pytest.fixture
def existing_player_id():
    """
    Provide a player ID that is expected to exist before deletion.

    NOTE: The OpenAPI specification does not define how to create a player,
    so this fixture assumes that a player with ID 1 already exists in the
    test environment. Adjust the implementation as needed to ensure the
    player exists (e.g., by creating it via another endpoint if available).
    """
    return 1  # <-- adjust as appropriate for the test environment


def test_delete_player_returns_204(existing_player_id):
    """
    The system shall delete the specified player and respond with HTTP 204
    when DELETE /players/{playerId} is called.
    """
    url = f"{BASE_URL}/players/{existing_player_id}"
    response = requests.delete(url, timeout=TIMEOUT)

    # Assert that the response status code is one of the documented successful
    # 2xx codes for this operation. The requirement explicitly requires 204.
    assert response.status_code == 204, f"Expected HTTP 204, got {response.status_code}"
