import pytest
import requests
import random

BASE_URL = "http://127.0.0.1:8000"

def test_put_nonexistent_player_returns_404():
    """
    The system shall respond with HTTP 404 when PUT targets a playerId that does not exist.
    Since the OpenAPI spec defines the PUT operation on /players/squadnumber/{squad_number},
    this test verifies that a PUT to a non‑existent squad number returns 404.
    """
    # Generate a unique squad number unlikely to exist
    squad_number = random.randint(1_000_000, 9_999_999)

    # Create a player with this squad number
    player_payload = {
        "firstName": "Test",
        "lastName": "User",
        "squadNumber": squad_number,
        "position": "Midfielder"
    }
    create_resp = requests.post(
        f"{BASE_URL}/players/",
        json=player_payload,
        timeout=20
    )
    # The POST should succeed with 201 Created
    assert create_resp.status_code == 201, f"Expected 201 Created, got {create_resp.status_code}"

    # Delete the player to ensure it no longer exists
    delete_resp = requests.delete(
        f"{BASE_URL}/players/squadnumber/{squad_number}",
        timeout=20
    )
    # The DELETE should succeed with 204 No Content
    assert delete_resp.status_code == 204, f"Expected 204 No Content, got {delete_resp.status_code}"

    # Attempt to update the now‑nonexistent player
    update_payload = {
        "firstName": "Updated",
        "lastName": "User",
        "squadNumber": squad_number,
        "position": "Forward"
    }
    put_resp = requests.put(
        f"{BASE_URL}/players/squadnumber/{squad_number}",
        json=update_payload,
        timeout=20
    )
    # The PUT should return 404 Not Found for a non‑existent squad number
    assert put_resp.status_code == 404, f"Expected 404 Not Found, got {put_resp.status_code}"
    # Optionally, verify that the response body contains a 404 error message
    # (not required by the spec, but useful for debugging)
    try:
        error_content = put_resp.json()
    except ValueError:
        error_content = None
    assert error_content is not None, "Expected JSON error response"
    assert "detail" in error_content, "Expected 'detail' field in error response"
    assert error_content["detail"] == "Not Found", f"Unexpected error detail: {error_content['detail']}"
