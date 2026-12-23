import uuid
import random
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_post_players_without_nickname_optional():
    """
    The system shall accept POST /players/ payloads without a nickname field
    and treat nickname as optional.
    """
    # Generate unique data to avoid collisions
    squad_number = random.randint(1000, 9999)
    payload = {
        "firstName": "John",
        "lastName": "Doe",
        "squadNumber": squad_number,
        "position": "Forward"
    }

    # Send POST request without a nickname field
    response = requests.post(
        f"{BASE_URL}/players/",
        json=payload,
        timeout=20
    )

    # The operation is documented to return 201 on success
    assert response.status_code == 201, f"Expected status 201, got {response.status_code}"

    data = response.json()

    # Assert that the response contains the required fields
    required_fields = {"id", "firstName", "lastName", "squadNumber", "position"}
    assert required_fields.issubset(data.keys()), f"Missing required fields: {required_fields - data.keys()}"

    # Verify that the returned data matches the sent payload
    assert data["firstName"] == payload["firstName"], "firstName mismatch"
    assert data["lastName"] == payload["lastName"], "lastName mismatch"
    assert data["squadNumber"] == payload["squadNumber"], "squadNumber mismatch"
    assert data["position"] == payload["position"], "position mismatch"

    # Verify that the returned id is a valid UUID
    try:
        uuid_obj = uuid.UUID(data["id"])
    except ValueError:
        pytest.fail(f"Returned id is not a valid UUID: {data['id']}")

    # Note: The OpenAPI spec does not mention a 'nickname' field, but the requirement
    # states that it should be optional. This test ensures that omitting the field
    # does not cause a validation error. If the service rejects the request, the
    # status code assertion above will fail.
