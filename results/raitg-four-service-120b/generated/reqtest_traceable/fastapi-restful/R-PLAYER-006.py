import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_create_player_returns_201():
    """
    The system shall create a player and respond with HTTP 201 when POST /players/
    receives a valid Player payload.
    """
    # NOTE: The exact schema of a valid Player payload is not documented in the
    # provided OpenAPI specification. The following payload is a reasonable guess
    # based on typical player attributes. Adjust the fields as needed to match the
    # actual service implementation.
    player_payload = {
        "name": "Test Player",
        "email": "test.player@example.com",
        "age": 30
    }

    response = requests.post(
        f"{BASE_URL}/players/",
        json=player_payload,
        timeout=TIMEOUT
    )

    # Assert that the response status code is the documented success code (201)
    assert response.status_code == 201, f"Expected status code 201, got {response.status_code}"
