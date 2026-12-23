import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_squad_number_validation():
    """
    The system shall respond with HTTP 422 when squadNumber is not a positive integer.
    This test verifies that a non‑positive squad number (0) results in a 422 Unprocessable Entity.
    """
    squad_number = 0  # non‑positive integer
    url = f"{BASE_URL}/players/squadnumber/{squad_number}"
    response = requests.get(url, timeout=20)
    assert response.status_code == 422, (
        f"Expected 422 for squadNumber={squad_number}, got {response.status_code}"
    )
