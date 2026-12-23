import uuid
import random
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

def _create_player(data):
    """Create a player via POST /players/. Retries on 409 conflict."""
    url = f"{BASE_URL}/players/"
    while True:
        resp = requests.post(url, json=data, timeout=TIMEOUT)
        if resp.status_code == 201:
            return resp.json()
        if resp.status_code == 409:
            # Conflict: try with a new squad number
            data["squadNumber"] = random.randint(1000, 9999)
            continue
        resp.raise_for_status()

def _delete_player_by_squad(squad_number):
    """Delete a player via DELETE /players/squadnumber/{squad_number}."""
    url = f"{BASE_URL}/players/squadnumber/{squad_number}"
    try:
        resp = requests.delete(url, timeout=TIMEOUT)
        # 204 No Content on success, 404 if not found
        if resp.status_code not in (204, 404):
            resp.raise_for_status()
    except requests.RequestException:
        # Ignore errors during cleanup
        pass

@pytest.fixture
def players():
    """Create two distinct players and yield their data. Clean up after test."""
    squad1 = random.randint(1000, 9999)
    squad2 = random.randint(1000, 9999)
    # Ensure distinct squad numbers
    while squad2 == squad1:
        squad2 = random.randint(1000, 9999)

    player1_data = {
        "firstName": f"TestFirst-{uuid.uuid4()}",
        "lastName": f"TestLast-{uuid.uuid4()}",
        "squadNumber": squad1,
        "position": "Midfielder",
    }
    player2_data = {
        "firstName": f"TestFirst-{uuid.uuid4()}",
        "lastName": f"TestLast-{uuid.uuid4()}",
        "squadNumber": squad2,
        "position": "Defender",
    }

    player1 = _create_player(player1_data)
    player2 = _create_player(player2_data)

    yield {
        "player1": player1,
        "player2": player2,
        "data1": player1_data,
        "data2": player2_data,
    }

    # Cleanup
    _delete_player_by_squad(squad1)
    _delete_player_by_squad(squad2)

def test_update_squad_number_collision(players):
    """
    The system shall respond with HTTP 409 when the updated squadNumber collides
    with another player's squadNumber.
    """
    player1 = players["player1"]
    player2 = players["player2"]
    data1 = players["data1"]
    data2 = players["data2"]

    # Attempt to update player1's squadNumber to player2's squadNumber
    url = f"{BASE_URL}/players/squadnumber/{data1['squadNumber']}"
    # Body uses the new squadNumber that collides
    update_body = {
        "firstName": data1["firstName"],
        "lastName": data1["lastName"],
        "squadNumber": data2["squadNumber"],  # collision
        "position": data1["position"],
    }

    resp = requests.put(url, json=update_body, timeout=TIMEOUT)

    # Assert that the response status code is 409 Conflict
    assert resp.status_code == 409, (
        f"Expected 409 Conflict when updating squadNumber to a duplicate value, "
        f"but got {resp.status_code}. Response body: {resp.text}"
    )

    # Note: The specification for the PUT operation lists 204 and 422 as
    # documented success and error codes, but the requirement explicitly
    # states that a collision should result in 409. This test verifies that
    # behavior. If the implementation returns 200 or 204 instead of 409,
    # the test will fail, indicating a defect.
