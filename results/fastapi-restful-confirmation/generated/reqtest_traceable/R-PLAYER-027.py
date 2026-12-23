import random
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

@pytest.fixture
def create_player():
    """
    Create a new player with unique squad number to avoid conflicts.
    Returns the POST response object.
    """
    # Generate a random squad number that is unlikely to collide
    squad_number = random.randint(10000, 99999)
    payload = {
        "firstName": "Test",
        "lastName": "User",
        "squadNumber": squad_number,
        "position": "Midfielder"
    }
    response = requests.post(f"{BASE_URL}/players/", json=payload, timeout=20)

    # If the service returns a conflict, retry with a new squad number
    if response.status_code == 409:
        squad_number = random.randint(10000, 99999)
        payload["squadNumber"] = squad_number
        response = requests.post(f"{BASE_URL}/players/", json=payload, timeout=20)

    return response

def test_location_header_on_create(create_player):
    """
    Verify that a POST to /players/ returns a 201 Created response
    with a Location header pointing to /players/{new_id}.
    """
    resp = create_player
    assert resp.status_code == 201, f"Expected 201 Created, got {resp.status_code}"

    # Parse the JSON body to obtain the new player's UUID
    data = resp.json()
    new_id = data.get("id")
    assert new_id is not None, "Response body missing 'id' field"

    # Retrieve the Location header from the response
    location = resp.headers.get("Location")
    assert location is not None, "Missing Location header in response"

    # The specification requires the header to be exactly '/players/{new_id}'
    expected_location = f"/players/{new_id}"
    assert location == expected_location, (
        f"Expected Location header '{expected_location}', got '{location}'"
    )

    # Note: The test assumes the service uses a relative path for the Location header.
    # If the service returns an absolute URL, the assertion will fail, indicating a defect.
