import re
import uuid

import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def generate_unique_player_payload():
    """Create a minimal, unique payload for creating a player."""
    # The exact schema is not documented; we use a simple JSON object with a unique name.
    return {"name": f"test-player-{uuid.uuid4()}"}


@pytest.fixture(scope="module")
def session():
    """Provide a requests session for the tests."""
    with requests.Session() as s:
        yield s


def test_create_player_returns_location_header(session):
    """
    Verify that a successful player creation returns 201 Created
    and includes a Location header of the form /players/{new_id}.
    """
    url = f"{BASE_URL}/players"
    payload = generate_unique_player_payload()

    response = session.post(url, json=payload, timeout=TIMEOUT)

    # Requirement: response must be 201 Created (or any documented 2xx if multiple are allowed,
    # but the requirement explicitly mentions 201, so we assert 201).
    assert response.status_code == 201, f"Expected status code 201, got {response.status_code}"

    # Requirement: Location header must be set.
    assert "Location" in response.headers, "Location header is missing in the response"

    location = response.headers["Location"]

    # Requirement: Location must follow the pattern /players/{new_id}.
    # The exact format of {new_id} is not documented; we assert it starts with the expected prefix
    # and contains at least one additional path segment.
    pattern = r"^/players/.+$"
    assert re.match(pattern, location), f"Location header '{location}' does not match pattern '{pattern}'"

    # Optional sanity check: the new_id part should not be empty.
    # This comment records uncertainty about the exact ID format (e.g., numeric, UUID).
    new_id = location.split("/")[-1]
    assert new_id, "The player ID extracted from Location header is empty"
