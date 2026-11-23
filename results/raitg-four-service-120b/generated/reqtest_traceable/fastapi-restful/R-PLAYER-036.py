import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"


def test_delete_players_collection_returns_405():
    """
    Verify that the service responds with HTTP 405 (Method Not Allowed)
    when a DELETE request is sent to the /players/ collection endpoint.
    """
    url = f"{BASE_URL}/players/"
    response = requests.delete(url, timeout=20)

    # The requirement explicitly states that a DELETE on /players/ must return 405.
    assert response.status_code == 405, f"Expected status code 405, got {response.status_code}"
