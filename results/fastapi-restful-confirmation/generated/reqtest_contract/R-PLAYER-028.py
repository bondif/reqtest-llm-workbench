import requests
import uuid
import random

BASE_URL = "http://127.0.0.1:8000"

def test_players_table_created_at_startup():
    """
    Verify that the players table is created at application startup by ensuring
    that a POST request to create a new player succeeds with a 201 status code.
    """
    # Generate unique test data
    squad_number = random.randint(1, 1_000_000)
    payload = {
        "firstName": f"TestFirst{uuid.uuid4().hex[:6]}",
        "lastName": f"TestLast{uuid.uuid4().hex[:6]}",
        "squadNumber": squad_number,
        "position": "Midfielder"  # position is an ordinary text field per spec
    }

    # Create a new player
    resp = requests.post(f"{BASE_URL}/players/", json=payload, timeout=20)
    assert resp.status_code == 201, f"Expected 201 Created, got {resp.status_code}"
    data = resp.json()

    # Assert that all required fields are present in the response
    for key in ["id", "firstName", "lastName", "squadNumber", "position"]:
        assert key in data, f"Response missing required field '{key}'"

    # Assert that the returned squadNumber matches the request
    assert data["squadNumber"] == squad_number, (
        f"Returned squadNumber {data['squadNumber']} does not match requested {squad_number}"
    )

    # Cleanup: delete the created player to keep the test idempotent
    del_resp = requests.delete(
        f"{BASE_URL}/players/squadnumber/{squad_number}", timeout=20
    )
    assert del_resp.status_code == 204, (
        f"Cleanup delete failed, expected 204 No Content, got {del_resp.status_code}"
    )
