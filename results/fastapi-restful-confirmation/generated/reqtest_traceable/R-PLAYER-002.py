import uuid
import random
import string
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def random_string(length=8):
    return "".join(random.choices(string.ascii_letters, k=length))

def random_int(min_value=1, max_value=99):
    return random.randint(min_value, max_value)

@pytest.mark.timeout(30)
def test_get_player_by_id_returns_correct_object():
    """
    Test that a GET request to /players/{playerId} returns the corresponding
    player object with a 200 status code and the correct data.
    """
    # Create a unique player via POST
    player_payload = {
        "firstName": random_string(),
        "lastName": random_string(),
        "squadNumber": random_int(),
        "position": random_string()
    }

    post_response = requests.post(
        f"{BASE_URL}/players/",
        json=player_payload,
        timeout=20
    )
    assert post_response.status_code == 201, f"Expected 201 Created, got {post_response.status_code}"
    created_player = post_response.json()

    # Ensure the response contains an id field that is a valid UUID
    assert "id" in created_player, "Response JSON missing 'id' field"
    try:
        created_uuid = uuid.UUID(created_player["id"])
    except ValueError:
        pytest.fail(f"Returned id '{created_player['id']}' is not a valid UUID")

    # Retrieve the player by ID
    get_response = requests.get(
        f"{BASE_URL}/players/{created_player['id']}",
        timeout=20
    )
    assert get_response.status_code == 200, f"Expected 200 OK, got {get_response.status_code}"
    retrieved_player = get_response.json()

    # Verify that the retrieved player matches the created data
    assert retrieved_player["id"] == created_player["id"], "Returned id does not match created id"
    assert retrieved_player["firstName"] == player_payload["firstName"], "firstName mismatch"
    assert retrieved_player["lastName"] == player_payload["lastName"], "lastName mismatch"
    assert retrieved_player["squadNumber"] == player_payload["squadNumber"], "squadNumber mismatch"
    assert retrieved_player["position"] == player_payload["position"], "position mismatch"

    # Optional fields may be omitted or null; we do not assert their presence
    # but we can check that they are either None or not present
    for optional_field in ["middleName", "dateOfBirth", "abbrPosition", "team", "league", "starting11"]:
        if optional_field in retrieved_player:
            # If present, ensure it is either None or of an appropriate type
            if optional_field == "starting11":
                assert isinstance(retrieved_player[optional_field], bool) or retrieved_player[optional_field] is None, \
                    f"{optional_field} should be bool or None"
            else:
                assert retrieved_player[optional_field] is None, f"{optional_field} should be None if present"

    # Ensure the id field is a string
    assert isinstance(retrieved_player["id"], str), "id field is not a string"

    # Ensure squadNumber is an integer
    assert isinstance(retrieved_player["squadNumber"], int), "squadNumber is not an integer"

    # Ensure firstName, lastName, position are strings
    assert isinstance(retrieved_player["firstName"], str), "firstName is not a string"
    assert isinstance(retrieved_player["lastName"], str), "lastName is not a string"
    assert isinstance(retrieved_player["position"], str), "position is not a string"
