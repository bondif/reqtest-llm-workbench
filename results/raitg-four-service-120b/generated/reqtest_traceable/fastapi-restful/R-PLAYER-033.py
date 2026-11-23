import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def _get_json(path: str):
    """Helper to GET a JSON response with a finite timeout."""
    resp = requests.get(f"{BASE_URL}{path}", timeout=TIMEOUT)
    # Accept any documented 2xx success code (spec is empty, so we accept any 2xx)
    assert resp.status_code // 100 == 2, f"Unexpected status code {resp.status_code}"
    return resp.json()


def _extract_players(payload):
    """
    Normalise the payload to a list of player objects.

    The OpenAPI spec does not describe the exact shape, so we try common
    conventions:
      * a top‑level list
      * a dict with a key like "players", "items", or "data" containing a list
      * a single player object (treated as a list of one)
    """
    if isinstance(payload, list):
        return payload

    if isinstance(payload, dict):
        for key in ("players", "items", "data"):
            if key in payload and isinstance(payload[key], list):
                return payload[key]
        # No known container key – treat the dict itself as a single player
        return [payload]

    pytest.fail(f"Unexpected response format: {type(payload)}")


def test_players_collection_includes_name_fields():
    """
    Verify that every player object returned by the collection endpoint
    contains both `firstName` and `lastName` fields.
    """
    # Uncertainty: exact collection endpoint is not documented; using a common convention.
    data = _get_json("/players")
    players = _extract_players(data)

    assert players, "Player collection is empty"

    for idx, player in enumerate(players):
        assert isinstance(player, dict), f"Player at index {idx} is not a JSON object"
        assert "firstName" in player, f"`firstName` missing in player at index {idx}"
        assert "lastName" in player, f"`lastName` missing in player at index {idx}"


def test_single_player_includes_name_fields():
    """
    Verify that a single‑player endpoint also includes the required name fields.
    """
    # Uncertainty: the identifier used for a known player is not documented.
    # Using `1` as a typical example; the service should return 404 if the player does not exist,
    # which would cause the test to fail – acceptable for a conforming service that has at least one player.
    player = _get_json("/players/1")

    # The response might be a player object directly or wrapped in a container.
    if isinstance(player, dict) and any(k in player for k in ("firstName", "lastName")):
        player_obj = player
    else:
        # Try to extract from a possible wrapper (e.g., {"player": {...}})
        for wrapper_key in ("player", "data", "item"):
            if isinstance(player, dict) and wrapper_key in player:
                player_obj = player[wrapper_key]
                break
        else:
            pytest.fail("Unable to locate player object in response")

    assert isinstance(player_obj, dict), "Extracted player is not a JSON object"
    assert "firstName" in player_obj, "`firstName` missing in single player response"
    assert "lastName" in player_obj, "`lastName` missing in single player response"
