import random
import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds per request

@pytest.fixture(scope="module")
def session():
    """Provide a requests session with a timeout."""
    with requests.Session() as s:
        yield s

def test_put_idempotency(session):
    """
    Test that repeated PUTs with identical payload produce the same terminal state.
    """
    # Generate a unique squad number to avoid collisions
    squad_number = random.randint(10000, 99999)

    # Payload for creating a new player
    create_payload = {
        "firstName": "TestFirst",
        "lastName": "TestLast",
        "squadNumber": squad_number,
        "position": "Midfielder"
    }

    # Create the player
    create_resp = session.post(
        f"{BASE_URL}/players/",
        json=create_payload,
        timeout=TIMEOUT
    )
    assert create_resp.status_code == 201, f"Expected 201 Created, got {create_resp.status_code}"
    created_player = create_resp.json()
    # Ensure the created squad number matches
    assert created_player.get("squadNumber") == squad_number

    # Payload for updating the player (identical to creation payload)
    update_payload = {
        "firstName": "TestFirst",
        "lastName": "TestLast",
        "squadNumber": squad_number,
        "position": "Midfielder"
    }

    try:
        # First PUT
        put_resp1 = session.put(
            f"{BASE_URL}/players/squadnumber/{squad_number}",
            json=update_payload,
            timeout=TIMEOUT
        )
        assert put_resp1.status_code == 204, f"Expected 204 No Content, got {put_resp1.status_code}"

        # Retrieve state after first PUT
        get_resp1 = session.get(
            f"{BASE_URL}/players/squadnumber/{squad_number}",
            timeout=TIMEOUT
        )
        assert get_resp1.status_code == 200, f"Expected 200 OK, got {get_resp1.status_code}"
        state1 = get_resp1.json()

        # Second PUT with identical payload
        put_resp2 = session.put(
            f"{BASE_URL}/players/squadnumber/{squad_number}",
            json=update_payload,
            timeout=TIMEOUT
        )
        assert put_resp2.status_code == 204, f"Expected 204 No Content, got {put_resp2.status_code}"

        # Retrieve state after second PUT
        get_resp2 = session.get(
            f"{BASE_URL}/players/squadnumber/{squad_number}",
            timeout=TIMEOUT
        )
        assert get_resp2.status_code == 200, f"Expected 200 OK, got {get_resp2.status_code}"
        state2 = get_resp2.json()

        # The terminal state should be identical after both PUTs
        assert state1 == state2, "State differs after repeated identical PUTs"

    finally:
        # Clean up: delete the created player
        delete_resp = session.delete(
            f"{BASE_URL}/players/squadnumber/{squad_number}",
            timeout=TIMEOUT
        )
        # The spec defines 204 for successful delete; ignore if already deleted
        assert delete_resp.status_code == 204, f"Cleanup failed, expected 204, got {delete_resp.status_code}"
        # Note: If the delete fails due to the player not existing, the test would fail here,
        # but that would indicate a problem with the test setup rather than the requirement.
