import uuid

import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"


@pytest.fixture
def create_player():
    """
    Create a player to obtain a valid UUID for the PUT request.
    The player is created with unique data to avoid collisions.
    """
    payload = {
        "firstName": f"TestFirst{uuid.uuid4()}",
        "lastName": f"TestLast{uuid.uuid4()}",
        "squadNumber": 99,
        "position": "Midfielder",
    }
    resp = requests.post(f"{BASE_URL}/players/", json=payload, timeout=20)
    assert resp.status_code == 201, f"Player creation failed: {resp.status_code} {resp.text}"
    data = resp.json()
    yield data["id"]
    # Optional cleanup could be performed here if the API supports deletion by ID.


def test_put_without_body_returns_422(create_player):
    """
    The system shall respond with HTTP 422 when PUT /players/{playerId}
    is called without a request body.
    """
    player_id = create_player
    url = f"{BASE_URL}/players/{player_id}"
    # Send PUT without a body; requests will send an empty payload.
    resp = requests.put(url, timeout=20)
    assert resp.status_code == 422, f"Expected 422, got {resp.status_code}"
    # The response body should contain validation error details as per the OpenAPI spec.
    assert isinstance(resp.json(), dict), "Response body is not JSON"
    assert "detail" in resp.json(), "Missing 'detail' key in validation error response"
    # Note: The exact structure of the validation error is defined by FastAPI's
    # HTTPValidationError schema; we only assert the presence of the key to
    # avoid making assumptions about the error message content.
