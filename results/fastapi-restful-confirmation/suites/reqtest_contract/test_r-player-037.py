import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_get_players_by_squadnumber_non_integer_returns_422():
    """
    The system shall respond with HTTP 422 when GET /players/squadNumber/{value}
    receives a non‑integer segment.
    """
    # Use a clearly non‑integer path segment
    non_integer_segment = "abc"
    url = f"{BASE_URL}/players/squadnumber/{non_integer_segment}"
    response = requests.get(url, timeout=20)

    # The OpenAPI spec documents a 422 error response for validation errors
    assert response.status_code == 422, (
        f"Expected status code 422 for non‑integer squad number, "
        f"got {response.status_code} with body: {response.text}"
    )
