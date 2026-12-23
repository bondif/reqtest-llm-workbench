import random
import string
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def _delete_player_by_squad(squad_number: int) -> None:
    """Attempt to delete a player by squad number; ignore 404."""
    url = f"{BASE_URL}/players/squadnumber/{squad_number}"
    try:
        requests.delete(url, timeout=TIMEOUT)
    except requests.RequestException:
        pass  # ignore network errors during cleanup


@pytest.fixture(scope="module")
def player():
    """
    Create a new player with unique squad number and clean up after tests.
    Returns the JSON response from the POST request.
    """
    # Generate a unique squad number unlikely to collide
    squad_number = random.randint(10000, 99999)

    # Ensure no existing player with this squad number
    _delete_player_by_squad(squad_number)

    payload = {
        "firstName": "TestFirstName",
        "lastName": "TestLastName",
        "squadNumber": squad_number,
        "position": "Midfielder",
    }

    url = f"{BASE_URL}/players/"
    response = requests.post(url, json=payload, timeout=TIMEOUT)
    assert response.status_code == 201, f"Expected 201 Created, got {response.status_code}"
    data = response.json()

    # Verify that the response contains the required fields
    assert "firstName" in data, "Response missing 'firstName' field"
    assert "lastName" in data, "Response missing 'lastName' field"

    yield data

    # Cleanup: delete the created player
    _delete_player_by_squad(squad_number)


def test_post_response_includes_firstname_lastname(player):
    """
    The POST /players/ response must include 'firstName' and 'lastName'.
    """
    assert "firstName" in player, "POST response missing 'firstName'"
    assert "lastName" in player, "POST response missing 'lastName'"


def test_get_by_id_includes_firstname_lastname(player):
    """
    The GET /players/{player_id} response must include 'firstName' and 'lastName'.
    """
    player_id = player["id"]
    url = f"{BASE_URL}/players/{player_id}"
    response = requests.get(url, timeout=TIMEOUT)
    assert response.status_code == 200, f"Expected 200 OK, got {response.status_code}"
    data = response.json()
    assert "firstName" in data, "GET by ID response missing 'firstName'"
    assert "lastName" in data, "GET by ID response missing 'lastName'"


def test_get_all_includes_firstname_lastname(player):
    """
    Every player in the GET /players/ collection must include 'firstName' and 'lastName'.
    """
    url = f"{BASE_URL}/players/"
    response = requests.get(url, timeout=TIMEOUT)
    assert response.status_code == 200, f"Expected 200 OK, got {response.status_code}"
    data = response.json()
    assert isinstance(data, list), "GET all response is not a list"

    # Ensure at least one player (the one we created) is present
    assert any(p["id"] == player["id"] for p in data), "Created player not found in GET all"

    for p in data:
        assert "firstName" in p, f"Player {p.get('id')} missing 'firstName'"
        assert "lastName" in p, f"Player {p.get('id')} missing 'lastName'"


def test_get_by_squad_includes_firstname_lastname(player):
    """
    The GET /players/squadnumber/{squad_number} response must include 'firstName' and 'lastName'.
    """
    squad_number = player["squadNumber"]
    url = f"{BASE_URL}/players/squadnumber/{squad_number}"
    response = requests.get(url, timeout=TIMEOUT)
    assert response.status_code == 200, f"Expected 200 OK, got {response.status_code}"
    data = response.json()
    assert "firstName" in data, "GET by squad response missing 'firstName'"
    assert "lastName" in data, "GET by squad response missing 'lastName'"

    # Verify that the returned player matches the created one
    assert data["id"] == player["id"], "Returned player ID does not match created player"
    assert data["squadNumber"] == squad_number, "Returned squad number does not match"

# Note: The tests above assert the presence of 'firstName' and 'lastName' in all relevant
# player responses, directly reflecting the requirement. No additional behavior is
# asserted beyond what is documented in the OpenAPI specification.
