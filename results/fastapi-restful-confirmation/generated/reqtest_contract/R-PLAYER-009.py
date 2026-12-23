import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_post_players_invalid_body_returns_422():
    """
    The system shall respond with HTTP 422 Unprocessable Entity when POST /players/
    receives a body that fails Player schema validation.
    """
    url = f"{BASE_URL}/players/"
    # Payload missing required fields: lastName, squadNumber, position
    payload = {"firstName": "John"}
    response = requests.post(url, json=payload, timeout=20)
    assert response.status_code == 422, (
        f"Expected status code 422 for invalid Player payload, "
        f"but got {response.status_code}"
    )
