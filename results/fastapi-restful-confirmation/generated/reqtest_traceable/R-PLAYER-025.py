import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds per request

@pytest.fixture(scope="module")
def session():
    """Provide a requests session for the test module."""
    with requests.Session() as s:
        yield s

def test_get_players_empty_table(session):
    """
    The system shall respond to GET /players when the table is empty with HTTP 200
    and an empty JSON array.
    """
    # Ensure the test player does not exist before starting
    squad_number = 99999
    delete_url = f"{BASE_URL}/players/squadnumber/{squad_number}"
    try:
        resp = session.delete(delete_url, timeout=TIMEOUT)
        # Accept 204 (success) or 404 (not found) as the player may not exist
        assert resp.status_code in (204, 404), f"Unexpected status on delete: {resp.status_code}"
    except requests.RequestException as e:
        pytest.fail(f"Failed to delete pre-existing test player: {e}")

    # Create a test player to guarantee the table is not empty initially
    create_url = f"{BASE_URL}/players/"
    player_payload = {
        "firstName": "Test",
        "lastName": "Player",
        "squadNumber": squad_number,
        "position": "Midfielder"
    }
    try:
        resp = session.post(create_url, json=player_payload, timeout=TIMEOUT)
        assert resp.status_code == 201, f"Player creation failed with status {resp.status_code}"
    except requests.RequestException as e:
        pytest.fail(f"Failed to create test player: {e}")

    # Delete the test player to restore an empty table
    try:
        resp = session.delete(delete_url, timeout=TIMEOUT)
        assert resp.status_code == 204, f"Player deletion failed with status {resp.status_code}"
    except requests.RequestException as e:
        pytest.fail(f"Failed to delete test player: {e}")

    # Now the table should be empty; perform the GET request
    get_url = f"{BASE_URL}/players/"
    try:
        resp = session.get(get_url, timeout=TIMEOUT)
    except requests.RequestException as e:
        pytest.fail(f"GET request failed: {e}")

    # Assert the response status code is 200
    assert resp.status_code == 200, f"Expected status 200, got {resp.status_code}"

    # Assert the response body is an empty JSON array
    try:
        data = resp.json()
    except ValueError:
        pytest.fail("Response is not valid JSON")

    assert isinstance(data, list), f"Expected JSON array, got {type(data).__name__}"
    assert len(data) == 0, f"Expected empty array, got {len(data)} items"
