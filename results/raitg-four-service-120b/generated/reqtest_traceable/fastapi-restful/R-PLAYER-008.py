import pytest
import requests
import uuid

BASE_URL = "http://127.0.0.1:8000"
# The exact endpoint for creating a player is not documented in the provided OpenAPI spec.
# Adjust PLAYER_ENDPOINT if the service uses a different path (e.g., "/api/players", "/players/create", etc.).
PLAYER_ENDPOINT = "/players"


def create_player(payload):
    """
    Helper to POST a new player to the service.
    Returns the ``requests.Response`` object.
    """
    url = f"{BASE_URL}{PLAYER_ENDPOINT}"
    return requests.post(url, json=payload, timeout=20)


def is_success_status(code):
    """Return True if the status code is any documented 2xx success code."""
    return 200 <= code < 300


@pytest.fixture
def unique_player_data():
    """
    Generate a unique set of player data.
    The only field required for this test is ``squadNumber``.
    Additional fields are included as placeholders and may be ignored by the service.
    """
    unique_id = uuid.uuid4().hex[:8]
    return {
        "name": f"Test Player {unique_id}",
        "squadNumber": 99,  # Chosen arbitrarily; the same value will be reused to trigger the conflict.
        "position": "Midfielder",
        # Add other fields if the API expects them.
    }


def test_duplicate_squad_number_returns_409(unique_player_data):
    """
    The system shall respond with HTTP 409 Conflict when the squadNumber in a new player
    already belongs to another player.
    """
    # First creation should succeed (any 2xx is acceptable per the requirement).
    first_resp = create_player(unique_player_data)
    assert is_success_status(first_resp.status_code), (
        f"Expected first player creation to succeed with a 2xx status, got {first_resp.status_code}"
    )

    # Attempt to create a second player with the same squadNumber.
    # Use a different name to ensure the only differing attribute is the squadNumber.
    second_payload = unique_player_data.copy()
    second_payload["name"] = f"{unique_player_data['name']} Duplicate"

    second_resp = create_player(second_payload)

    # The requirement explicitly states that a duplicate squadNumber must result in 409 Conflict.
    assert second_resp.status_code == 409, (
        f"Expected 409 Conflict for duplicate squadNumber, got {second_resp.status_code}"
    )
