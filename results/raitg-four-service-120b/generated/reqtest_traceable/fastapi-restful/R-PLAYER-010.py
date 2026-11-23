import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def put_player(player_id: str, payload: dict) -> requests.Response:
    """Helper to send a PUT request for a player."""
    url = f"{BASE_URL}/players/{player_id}"
    return requests.put(url, json=payload, timeout=TIMEOUT)


def get_player(player_id: str) -> requests.Response:
    """Helper to send a GET request for a player."""
    url = f"{BASE_URL}/players/{player_id}"
    return requests.get(url, timeout=TIMEOUT)


@pytest.fixture(scope="function")
def fresh_player():
    """
    Ensure a player exists before the replacement test runs.
    The fixture creates a player with a known ID and initial data.
    """
    player_id = "test-player-12345"
    original_payload = {"id": player_id, "name": "Original Name"}
    # Create (or ensure existence of) the player.
    resp = put_player(player_id, original_payload)
    # The OpenAPI spec does not document response codes, so we accept any 2xx as success.
    assert resp.status_code // 100 == 2, f"Setup PUT failed with status {resp.status_code}"
    yield player_id, original_payload
    # Cleanup could be added here if the service supports deletion (not documented).


def test_put_replaces_existing_player(fresh_player):
    """
    Verify that a PUT to /players/{playerId} with a matching ID replaces the existing player.
    """
    player_id, original_payload = fresh_player

    # Prepare updated data with the same ID but a different name.
    updated_payload = {"id": player_id, "name": "Updated Name"}

    # Perform the replacement PUT.
    replace_resp = put_player(player_id, updated_payload)

    # Requirement: the operation should succeed. Since the spec does not list specific
    # success codes, accept any 2xx response.
    assert replace_resp.status_code // 100 == 2, (
        f"PUT replacement returned unexpected status {replace_resp.status_code}"
    )

    # Retrieve the player to confirm the data was replaced.
    get_resp = get_player(player_id)
    assert get_resp.status_code // 100 == 2, (
        f"GET after replacement returned unexpected status {get_resp.status_code}"
    )
    data = get_resp.json()

    # Assert that the returned player reflects the updated payload.
    assert data.get("id") == player_id, "Returned player ID does not match requested ID"
    assert data.get("name") == updated_payload["name"], (
        "Player name was not updated by PUT operation"
    )

    # Additional fields, if any, are not asserted because they are not part of the requirement
    # and are not documented in the OpenAPI specification.
