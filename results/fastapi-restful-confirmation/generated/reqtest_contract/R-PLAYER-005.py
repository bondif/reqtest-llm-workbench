import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_get_player_by_nonexistent_squad_number_returns_404():
    """
    The system shall return HTTP 404 when no player has the requested squad number.
    """
    # Use a squad number that is unlikely to exist in the test database.
    # The exact value is arbitrary; we just need a number that is not present.
    squad_number = 9999999
    url = f"{BASE_URL}/players/squadnumber/{squad_number}"
    response = requests.get(url, timeout=20)

    # The OpenAPI spec for this operation lists only a 200 success response and a 422 error response.
    # However, the requirement explicitly states that a 404 should be returned when the squad number
    # does not exist.  Therefore we assert that the status code is 404.
    assert response.status_code == 404, (
        f"Expected HTTP 404 for nonexistent squad number {squad_number}, "
        f"but received {response.status_code}"
    )
