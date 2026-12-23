import random
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"


def test_create_player_with_empty_firstname_returns_422():
    """
    The system shall respond with HTTP 422 when the Player payload contains an empty firstName.
    """
    url = f"{BASE_URL}/players/"
    # Use a random squadNumber to avoid accidental conflicts; the value is otherwise arbitrary.
    payload = {
        "firstName": "",          # Empty firstName triggers validation error
        "lastName": "Doe",        # Required field, arbitrary value
        "squadNumber": random.randint(1, 99),  # Required field, unique-ish
        "position": "Forward"     # Required field, arbitrary value
    }

    response = requests.post(url, json=payload, timeout=20)

    assert (
        response.status_code == 422
    ), f"Expected status code 422 for empty firstName, got {response.status_code}"
