import uuid
import random
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds per request


def test_get_player_by_id_returns_correct_player():
    """
    Test that a GET request to /players/{playerId} returns the player object
    that was previously created via POST /players/.
    """
    # Create unique test data
    unique_suffix = uuid.uuid4().hex[:8]
    first_name = f"TestFirst{unique_suffix}"
    last_name = f"TestLast{unique_suffix}"
    squad_number = random.randint(1000, 9999)  # assume high enough to avoid collision
    position = "Forward"

    # Payload for creating a new player
    create_payload = {
        "firstName": first_name,
        "lastName": last_name,
        "squadNumber": squad_number,
        "position": position,
    }

    # POST /players/ to create the player
    create_resp = requests.post(
        f"{BASE_URL}/players/",
        json=create_payload,
        timeout=TIMEOUT,
    )
    assert create_resp.status_code == 201, f"Expected 201 Created, got {create_resp.status_code}"
    created = create_resp.json()

    # Verify the response contains required fields
    required_fields = {"id", "firstName", "lastName", "squadNumber", "position"}
    assert required_fields.issubset(created.keys()), f"Missing required fields in POST response: {required_fields - set(created.keys())}"

    # Validate that the returned values match what we sent
    assert created["firstName"] == first_name, "firstName mismatch after creation"
    assert created["lastName"] == last_name, "lastName mismatch after creation"
    assert created["squadNumber"] == squad_number, "squadNumber mismatch after creation"
    assert created["position"] == position, "position mismatch after creation"

    # Validate that the id is a valid UUID
    try:
        uuid_obj = uuid.UUID(created["id"])
    except ValueError:
        pytest.fail(f"Returned id is not a valid UUID: {created['id']}")

    player_id = created["id"]

    # GET /players/{playerId} to retrieve the player
    get_resp = requests.get(
        f"{BASE_URL}/players/{player_id}",
        timeout=TIMEOUT,
    )
    assert get_resp.status_code == 200, f"Expected 200 OK, got {get_resp.status_code}"
    retrieved = get_resp.json()

    # Verify the retrieved object contains required fields
    assert required_fields.issubset(retrieved.keys()), f"Missing required fields in GET response: {required_fields - set(retrieved.keys())}"

    # Validate that the retrieved values match the created values
    assert retrieved["id"] == player_id, "ID mismatch between POST and GET responses"
    assert retrieved["firstName"] == first_name, "firstName mismatch between POST and GET responses"
    assert retrieved["lastName"] == last_name, "lastName mismatch between POST and GET responses"
    assert retrieved["squadNumber"] == squad_number, "squadNumber mismatch between POST and GET responses"
    assert retrieved["position"] == position, "position mismatch between POST and GET responses"

    # Clean up: delete the created player
    delete_resp = requests.delete(
        f"{BASE_URL}/players/squadnumber/{squad_number}",
        timeout=TIMEOUT,
    )
    assert delete_resp.status_code == 204, f"Expected 204 No Content on delete, got {delete_resp.status_code}"
    # Note: If the delete fails, the test data may remain; this is acceptable for a single test run.
