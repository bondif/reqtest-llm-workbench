import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_get_nonexistent_player_returns_404():
    """
    Test that GET /players/{player_id} returns HTTP 404 when the player does not exist.
    """
    # Generate a UUID that is highly unlikely to exist in the system.
    # The OpenAPI spec does not guarantee uniqueness, but using uuid4() provides a unique value.
    nonexistent_id = uuid.uuid4()
    url = f"{BASE_URL}/players/{nonexistent_id}"
    response = requests.get(url, timeout=20)

    # The requirement explicitly states that a 404 should be returned for a missing player.
    assert response.status_code == 404, f"Expected 404, got {response.status_code}"
    # Optional: ensure the response body contains a detail message (common in FastAPI).
    # This is not required by the spec, so we do not assert on it.
