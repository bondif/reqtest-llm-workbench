import uuid
import time

import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"


def test_create_player_returns_201_and_valid_response():
    """
    Test that POST /players/ with a valid payload creates a player and returns HTTP 201.
    The response must include the required fields and a valid UUID for the new player.
    """
    # Unique test data to avoid collisions with existing players
    unique_id = uuid.uuid4().hex[:8]
    first_name = f"TestFirst_{unique_id}"
    last_name = "TestLast"
    # Use current timestamp as squad number to reduce the chance of conflict
    squad_number = int(time.time())
    position = "Forward"

    payload = {
        "firstName": first_name,
        "lastName": last_name,
        "squadNumber": squad_number,
        "position": position,
    }

    response = requests.post(
        f"{BASE_URL}/players/",
        json=payload,
        timeout=20,
    )

    # The requirement specifies that a successful creation returns HTTP 201
    assert response.status_code == 201, f"Expected status 201, got {response.status_code}"

    data = response.json()
    assert isinstance(data, dict), "Response body should be a JSON object"

    # Required fields in the response
    required_fields = {"id", "firstName", "lastName", "squadNumber", "position"}
    assert required_fields.issubset(data.keys()), f"Missing required fields: {required_fields - data.keys()}"

    # Validate that the returned id is a valid UUID
    try:
        uuid.UUID(data["id"])
    except ValueError:
        pytest.fail(f"Returned id is not a valid UUID: {data['id']}")

    # Verify that the returned data matches the request
    assert data["firstName"] == first_name
    assert data["lastName"] == last_name
    assert data["squadNumber"] == squad_number
    assert data["position"] == position
