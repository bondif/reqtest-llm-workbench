import uuid
import random
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_get_player_by_squad_number():
    """
    Test that the service returns the correct player for a given squad number.
    """
    # Create a unique player
    squad_number = random.randint(1000, 9999)
    player_payload = {
        "firstName": "TestFirstName",
        "lastName": "TestLastName",
        "squadNumber": squad_number,
        "position": "Forward",
        # Optional fields omitted; they are not required by the spec
    }

    # POST /players/
    post_resp = requests.post(
        f"{BASE_URL}/players/",
        json=player_payload,
        timeout=TIMEOUT,
    )
    assert post_resp.status_code == 201, f"POST failed: {post_resp.status_code} {post_resp.text}"
    created = post_resp.json()
    created_id = created.get("id")
    assert created_id is not None, "Created player missing 'id' field"

    # Validate that the created player has the expected fields
    required_fields = {"id", "firstName", "lastName", "squadNumber", "position"}
    assert required_fields.issubset(created.keys()), f"Missing required fields in POST response: {required_fields - set(created.keys())}"
    assert created["squadNumber"] == squad_number
    assert created["firstName"] == player_payload["firstName"]
    assert created["lastName"] == player_payload["lastName"]
    assert created["position"] == player_payload["position"]

    # GET /players/squadnumber/{squad_number}
    get_resp = requests.get(
        f"{BASE_URL}/players/squadnumber/{squad_number}",
        timeout=TIMEOUT,
    )
    assert get_resp.status_code == 200, f"GET failed: {get_resp.status_code} {get_resp.text}"
    fetched = get_resp.json()

    # Assert that the fetched player matches the created one
    assert required_fields.issubset(fetched.keys()), f"Missing required fields in GET response: {required_fields - set(fetched.keys())}"
    assert fetched["id"] == created_id, "Fetched player ID does not match created ID"
    assert fetched["squadNumber"] == squad_number, "Fetched squadNumber does not match requested squadNumber"
    assert fetched["firstName"] == player_payload["firstName"], "Fetched firstName does not match"
    assert fetched["lastName"] == player_payload["lastName"], "Fetched lastName does not match"
    assert fetched["position"] == player_payload["position"], "Fetched position does not match"

    # Clean up: DELETE /players/squadnumber/{squad_number}
    delete_resp = requests.delete(
        f"{BASE_URL}/players/squadnumber/{squad_number}",
        timeout=TIMEOUT,
    )
    assert delete_resp.status_code == 204, f"DELETE failed: {delete_resp.status_code} {delete_resp.text}"
