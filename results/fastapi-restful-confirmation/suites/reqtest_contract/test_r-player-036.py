import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_delete_players_collection_returns_405():
    """
    The system shall respond with HTTP 405 when using DELETE on /players/ (collection).
    """
    url = f"{BASE_URL}/players/"
    response = requests.delete(url, timeout=20)
    assert response.status_code == 405, f"Expected 405, got {response.status_code}"
