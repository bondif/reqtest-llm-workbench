import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


@pytest.fixture(scope="module")
def session():
    """Provide a requests session for the tests."""
    with requests.Session() as s:
        yield s


def test_get_player_returns_corresponding_object(session):
    """
    Verify that GET /players/{playerId} returns a player object whose 'id'
    matches the requested playerId.

    The OpenAPI spec does not document response codes, so any 2xx status is
    considered a successful response per the requirement.
    """
    # NOTE: The test assumes that a player with ID 1 exists in the service.
    # If the service does not have such a player, the test will fail, which
    # correctly indicates a deviation from the requirement.
    player_id = 1
    url = f"{BASE_URL}/players/{player_id}"

    response = session.get(url, timeout=TIMEOUT)

    # Assert that the response is a successful 2xx code.
    assert 200 <= response.status_code < 300, f"Expected 2xx status, got {response.status_code}"

    # Assert that the response body is JSON.
    try:
        data = response.json()
    except ValueError as e:
        pytest.fail(f"Response is not valid JSON: {e}")

    # Assert that the returned object contains an 'id' field matching the request.
    assert isinstance(data, dict), "Expected JSON object (dict) for player"
    assert "id" in data, "Player object missing 'id' field"
    assert data["id"] == player_id, f"Returned player id {data['id']} does not match requested {player_id}"
