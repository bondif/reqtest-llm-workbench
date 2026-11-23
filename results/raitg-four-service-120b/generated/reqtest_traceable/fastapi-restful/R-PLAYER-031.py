import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def create_player(name: str) -> dict:
    """
    Helper to create a player via POST /players/.
    Assumes the endpoint accepts a JSON body with at least a 'name' field
    and returns the created player representation containing an 'id'.
    """
    resp = requests.post(
        f"{BASE_URL}/players/",
        json={"name": name},
        timeout=TIMEOUT,
    )
    # Accept any documented successful 2xx response; fallback to generic check
    assert resp.status_code // 100 == 2, f"Unexpected status code {resp.status_code}"
    data = resp.json()
    assert "id" in data, "Created player response missing 'id'"
    return data


def test_players_are_listed_in_insertion_order():
    """
    The system shall list players in insertion (id) order on GET /players/.
    """
    # Create two distinct players
    player1 = create_player(name="test_player_one")
    player2 = create_player(name="test_player_two")

    id1 = player1["id"]
    id2 = player2["id"]

    # Retrieve the full list of players
    resp = requests.get(f"{BASE_URL}/players/", timeout=TIMEOUT)
    assert resp.status_code // 100 == 2, f"GET /players/ returned {resp.status_code}"
    players = resp.json()
    # Uncertainty: the exact structure of each player object is not documented;
    # we assume each entry contains an 'id' field.
    assert isinstance(players, list), "GET /players/ did not return a list"

    # Extract the ordered list of ids from the response
    ids_in_response = [p["id"] for p in players if "id" in p]

    # Ensure both created players are present
    assert id1 in ids_in_response, f"Player id {id1} not found in response"
    assert id2 in ids_in_response, f"Player id {id2} not found in response"

    # Verify insertion order: id1 should appear before id2
    index1 = ids_in_response.index(id1)
    index2 = ids_in_response.index(id2)
    assert index1 < index2, (
        f"Players are not listed in insertion order: id {id1} appears at position {index1}, "
        f"while later created id {id2} appears at position {index2}"
    )
