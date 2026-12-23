import uuid
import random
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def generate_unique_squad_number():
    """Generate a random squad number unlikely to collide with existing players."""
    return random.randint(1000, 9999)

@pytest.fixture
def valid_player_payload():
    """Return a valid Player payload with unique squad number."""
    squad_number = generate_unique_squad_number()
    return {
        "firstName": "John",
        "lastName": "Doe",
        "squadNumber": squad_number,
        "position": "Forward",
        # Optional fields omitted or set to null
        "middleName": None,
        "dateOfBirth": None,
        "abbrPosition": None,
        "team": None,
        "league": None,
        "starting11": None,
    }

def test_create_player_returns_201_and_valid_response(valid_player_payload):
    """
    The system shall create a player and respond with HTTP 201 when POST /players/
    receives a valid Player payload.
    """
    url = f"{BASE_URL}/players/"
    headers = {"Content-Type": "application/json"}
    response = requests.post(url, json=valid_player_payload, headers=headers, timeout=20)

    # Assert that the response status code is 201 Created
    assert response.status_code == 201, f"Expected status 201, got {response.status_code}"

    # Parse JSON response
    try:
        data = response.json()
    except ValueError:
        pytest.fail("Response body is not valid JSON")

    # Assert that the response contains an 'id' field
    assert "id" in data, "Response JSON does not contain 'id' field"

    # Assert that the 'id' is a valid UUID
    try:
        uuid_obj = uuid.UUID(data["id"])
    except (ValueError, TypeError):
        pytest.fail(f"Returned id '{data['id']}' is not a valid UUID")

    # Assert that returned player data matches the payload (excluding optional nulls)
    assert data.get("firstName") == valid_player_payload["firstName"], (
        f"firstName mismatch: expected {valid_player_payload['firstName']}, "
        f"got {data.get('firstName')}"
    )
    assert data.get("lastName") == valid_player_payload["lastName"], (
        f"lastName mismatch: expected {valid_player_payload['lastName']}, "
        f"got {data.get('lastName')}"
    )
    assert data.get("squadNumber") == valid_player_payload["squadNumber"], (
        f"squadNumber mismatch: expected {valid_player_payload['squadNumber']}, "
        f"got {data.get('squadNumber')}"
    )
    assert data.get("position") == valid_player_payload["position"], (
        f"position mismatch: expected {valid_player_payload['position']}, "
        f"got {data.get('position')}"
    )

    # Optional fields should be present and match the payload (nulls allowed)
    optional_fields = [
        "middleName",
        "dateOfBirth",
        "abbrPosition",
        "team",
        "league",
        "starting11",
    ]
    for field in optional_fields:
        assert field in data, f"Response JSON missing optional field '{field}'"
        assert data[field] == valid_player_payload[field], (
            f"Field '{field}' mismatch: expected {valid_player_payload[field]}, "
            f"got {data[field]}"
        )
