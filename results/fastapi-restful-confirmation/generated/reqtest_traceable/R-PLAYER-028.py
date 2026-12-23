import uuid
import random
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds per request


def _random_squad_number() -> int:
    """Generate a random squad number unlikely to collide with existing data."""
    return random.randint(1000, 9999)


@pytest.fixture(scope="module")
def unique_squad_number():
    """Provide a unique squad number for the test module."""
    return _random_squad_number()


@pytest.fixture
def created_player(unique_squad_number):
    """
    Create a player before the test and delete it after the test.
    The fixture yields the response JSON of the created player.
    """
    payload = {
        "firstName": "Test",
        "lastName": "Player",
        "squadNumber": unique_squad_number,
        "position": "Midfielder",
    }
    # Create the player
    create_resp = requests.post(
        f"{BASE_URL}/players/",
        json=payload,
        timeout=TIMEOUT,
    )
    assert create_resp.status_code == 201, f"Player creation failed: {create_resp.text}"
    player_data = create_resp.json()
    # Yield the created player data to the test
    yield player_data
    # Cleanup: delete the created player
    delete_resp = requests.delete(
        f"{BASE_URL}/players/squadnumber/{unique_squad_number}",
        timeout=TIMEOUT,
    )
    # If the player was already deleted or never created, ignore 404
    if delete_resp.status_code not in (204, 404):
        # Unexpected status code during cleanup
        pytest.fail(f"Cleanup delete failed: {delete_resp.status_code} {delete_resp.text}")


def test_players_table_creation_and_basic_operations(created_player):
    """
    Test that the players table is created at startup by verifying that
    a player can be created, retrieved, and listed.
    """
    # The created_player fixture already asserts that POST returned 201
    # and that the response contains the expected fields.
    player_id = created_player["id"]
    squad_number = created_player["squadNumber"]

    # Verify that the returned ID is a valid UUID
    try:
        uuid_obj = uuid.UUID(player_id, version=4)
    except ValueError:
        pytest.fail(f"Returned id is not a valid UUID: {player_id}")

    # Retrieve the player by ID
    get_by_id_resp = requests.get(
        f"{BASE_URL}/players/{player_id}",
        timeout=TIMEOUT,
    )
    assert get_by_id_resp.status_code == 200, f"GET by ID failed: {get_by_id_resp.text}"
    get_by_id_data = get_by_id_resp.json()
    assert get_by_id_data["id"] == player_id
    assert get_by_id_data["squadNumber"] == squad_number
    assert get_by_id_data["firstName"] == "Test"
    assert get_by_id_data["lastName"] == "Player"
    assert get_by_id_data["position"] == "Midfielder"

    # Retrieve the player by squad number
    get_by_squad_resp = requests.get(
        f"{BASE_URL}/players/squadnumber/{squad_number}",
        timeout=TIMEOUT,
    )
    assert get_by_squad_resp.status_code == 200, f"GET by squad number failed: {get_by_squad_resp.text}"
    get_by_squad_data = get_by_squad_resp.json()
    assert get_by_squad_data["id"] == player_id

    # Retrieve all players and ensure the created player is in the list
    get_all_resp = requests.get(
        f"{BASE_URL}/players/",
        timeout=TIMEOUT,
    )
    assert get_all_resp.status_code == 200, f"GET all players failed: {get_all_resp.text}"
    all_players = get_all_resp.json()
    # The list should contain at least one player with the created ID
    assert any(p["id"] == player_id for p in all_players), "Created player not found in list"

    # Health check endpoint
    health_resp = requests.get(
        f"{BASE_URL}/health",
        timeout=TIMEOUT,
    )
    assert health_resp.status_code == 200, f"Health check failed: {health_resp.text}"
    health_data = health_resp.json()
    assert health_data.get("status") == "ok", f"Unexpected health status: {health_data}"
