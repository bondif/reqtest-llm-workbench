import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

@pytest.fixture
def non_existent_player_id():
    """Generate a UUID that is unlikely to exist in the system."""
    return str(uuid.uuid4())

def test_put_nonexistent_player_returns_404(non_existent_player_id):
    """
    The system shall respond with HTTP 404 when PUT targets a playerId that does not exist.
    
    Note: The exact endpoint path for player resources is not documented in the provided
    OpenAPI specification. The test assumes a conventional REST pattern of
    `/players/{playerId}`. Adjust the `url` construction if the actual API uses a different
    path.
    """
    url = f"{BASE_URL}/players/{non_existent_player_id}"
    # Payload is arbitrary; the requirement only concerns the response code for a missing ID.
    payload = {"name": "Test Player", "score": 0}
    
    response = requests.put(url, json=payload, timeout=TIMEOUT)
    
    # Assert that the response status code is 404 as required.
    assert response.status_code == 404, f"Expected 404 for non‑existent player, got {response.status_code}"
