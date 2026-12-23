import uuid
import random
import string
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def random_string(length=8):
    return "".join(random.choices(string.ascii_letters, k=length))


def create_player():
    """
    Create a new player via the POST /players/ endpoint.
    Returns the JSON response containing the new player's id and squadNumber.
    """
    payload = {
        "firstName": random_string(),
        "lastName": random_string(),
        "squadNumber": random.randint(1, 99),
        "position": "Forward",
    }
    resp = requests.post(
        f"{BASE_URL}/players/",
        json=payload,
        timeout=TIMEOUT,
    )
    assert resp.status_code == 201, f"Player creation failed: {resp.status_code} {resp.text}"
    return resp.json()


@pytest.mark.timeout(TIMEOUT)
def test_put_player_id_mismatch_returns_400():
    """
    The system shall respond with HTTP 400 when the playerId in the path does not match the id in the PUT body.
    Since the OpenAPI specification for the PUT /players/squadnumber/{squad_number} operation does not
    include an 'id' field in the request body, we interpret the requirement as testing that the
    squadNumber in the path must match the squadNumber in the body. The specification only documents
    a 422 response for validation errors, but the requirement explicitly states a 400 response.
    This test will pass only if the service returns 400 for the mismatch, and will fail otherwise.
    """
    # Create a player to obtain a valid squad number and id
    created = create_player()
    original_squad = created["squadNumber"]
    player_id = created["id"]

    # Prepare a body with a different squadNumber to trigger the mismatch
    mismatched_squad = original_squad + 1 if original_squad < 99 else original_squad - 1
    payload = {
        "firstName": created["firstName"],
        "lastName": created["lastName"],
        "squadNumber": mismatched_squad,
        "position": created["position"],
    }

    # Perform the PUT request with the mismatched squadNumber
    resp = requests.put(
        f"{BASE_URL}/players/squadnumber/{original_squad}",
        json=payload,
        timeout=TIMEOUT,
    )

    # The requirement expects a 400 response for the mismatch
    assert resp.status_code == 400, (
        f"Expected HTTP 400 for squadNumber mismatch, got {resp.status_code}: {resp.text}"
    )
    # Optionally, verify that the response contains an error message (not required by spec)
    # assert "error" in resp.json() or resp.text, "Response should contain an error message"
