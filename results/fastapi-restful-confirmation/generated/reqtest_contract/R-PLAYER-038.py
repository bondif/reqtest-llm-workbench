import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_put_player_without_body_returns_422():
    """
    The system shall respond with HTTP 422 when PUT /players/squadnumber/{squad_number}
    is called without a request body, as specified by the requirement.
    """
    # Use an arbitrary squad number; the test focuses on the missing body, not on resource existence.
    squad_number = 9999
    url = f"{BASE_URL}/players/squadnumber/{squad_number}"
    response = requests.put(url, timeout=20)
    assert response.status_code == 422, (
        f"Expected status code 422 Unprocessable Entity for missing request body, "
        f"but received {response.status_code}"
    )
