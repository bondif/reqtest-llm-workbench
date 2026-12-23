import uuid
import random
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def create_player(first_name, last_name, squad_number, position):
    """Helper to create a player via POST /players/."""
    payload = {
        "firstName": first_name,
        "lastName": last_name,
        "squadNumber": squad_number,
        "position": position,
    }
    resp = requests.post(
        f"{BASE_URL}/players/",
        json=payload,
        timeout=TIMEOUT,
    )
    resp.raise_for_status()
    return resp.json()


def delete_player(squad_number):
    """Helper to delete a player via DELETE /players/squadnumber/{squad_number}."""
    requests.delete(
        f"{BASE_URL}/players/squadnumber/{squad_number}",
        timeout=TIMEOUT,
    )


@pytest.fixture
def player():
    """Create a player and ensure it is cleaned up after the test."""
    # Generate unique data
    unique_id = uuid.uuid4().hex[:8]
    first_name = f"First{unique_id}"
    last_name = f"Last{unique_id}"
    squad_number = random.randint(1000, 9999)
    position = "Midfielder"

    created = create_player(first_name, last_name, squad_number, position)
    try:
        yield created
    finally:
        delete_player(squad_number)


def test_put_squad_number_mismatch_returns_400(player):
    """
    The system shall respond with HTTP 400 when the squad_number in the path
    does not match the squad_number in the PUT body.
    """
    original_squad = player["squadNumber"]
    # Use a different squad number for the body
    mismatched_squad = original_squad + 1

    # Prepare body with mismatched squad number
    payload = {
        "firstName": player["firstName"],
        "lastName": player["lastName"],
        "squadNumber": mismatched_squad,
        "position": player["position"],
    }

    resp = requests.put(
        f"{BASE_URL}/players/squadnumber/{original_squad}",
        json=payload,
        timeout=TIMEOUT,
    )

    # Assert that the response status code is 400 Bad Request
    assert resp.status_code == 400, (
        f"Expected 400 when squad_number in body ({mismatched_squad}) "
        f"does not match path ({original_squad}), got {resp.status_code}"
    )
    # Optional: check that the response contains an error detail
    try:
        error = resp.json()
    except ValueError:
        error = None
    assert error is not None, "Expected JSON error response for 400 status"
    assert "detail" in error, "Expected 'detail' field in error response"
    # The exact error message may vary; we only assert presence of detail.
