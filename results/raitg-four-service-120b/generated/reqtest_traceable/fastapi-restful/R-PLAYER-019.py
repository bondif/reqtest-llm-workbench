import uuid

import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def _extract_player_id(response: requests.Response) -> str:
    """
    Helper to obtain the created player's identifier.

    The OpenAPI spec does not document how the ID is returned.
    Common patterns are a JSON body with an ``id`` field or a ``Location`` header.
    This function tries both approaches.
    """
    try:
        data = response.json()
        if isinstance(data, dict) and "id" in data:
            return str(data["id"])
    except ValueError:
        # Response is not JSON – ignore and try header fallback
        pass

    location = response.headers.get("Location")
    if location:
        # Assume the URL ends with the identifier, e.g. /players/123
        return location.rstrip("/").split("/")[-1]

    raise AssertionError("Unable to determine player ID from POST response")


def test_create_player_is_persisted():
    """
    Requirement: The system shall commit newly created players to the players table
    so subsequent GET requests return them.

    Note: The OpenAPI specification provided is empty, so the exact endpoint
    paths and payload formats are not documented. The test assumes conventional
    RESTful endpoints ``POST /players`` for creation and ``GET /players/{id}``
    for retrieval. Adjust the URLs or payload structure if the service uses
    different conventions.
    """
    # Unique test data to avoid collisions with existing records
    player_payload = {"name": f"TestPlayer-{uuid.uuid4()}"}

    # Create a new player
    create_resp = requests.post(
        f"{BASE_URL}/players",
        json=player_payload,
        timeout=TIMEOUT,
    )
    # Accept any documented 2xx success code (spec is empty, so we accept any 2xx)
    assert 200 <= create_resp.status_code < 300, f"Expected 2xx on player creation, got {create_resp.status_code}"

    # Extract the identifier of the newly created player
    player_id = _extract_player_id(create_resp)

    # Retrieve the player by ID
    get_resp = requests.get(
        f"{BASE_URL}/players/{player_id}",
        timeout=TIMEOUT,
    )
    assert 200 <= get_resp.status_code < 300, f"Expected 2xx on player retrieval, got {get_resp.status_code}"

    # Verify that the retrieved data corresponds to the created player
    try:
        retrieved_data = get_resp.json()
    except ValueError:
        pytest.fail("GET response did not contain valid JSON")

    # The requirement only states that the player must be persisted;
    # we therefore assert that the IDs match and, if the service returns the name,
    # that it matches the submitted value.
    assert str(retrieved_data.get("id")) == player_id, "Retrieved player ID does not match created ID"

    # The name field is part of the test payload; if the service echoes it back,
    # we verify consistency. If the field is absent, we simply skip the check.
    if "name" in retrieved_data:
        assert retrieved_data["name"] == player_payload["name"], "Retrieved player name does not match created name"
