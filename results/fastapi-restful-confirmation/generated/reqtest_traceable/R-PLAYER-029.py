import random
import string
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def random_int(min_value=10000, max_value=99999):
    return random.randint(min_value, max_value)


def random_string(length=8):
    return "".join(random.choices(string.ascii_letters, k=length))


@pytest.fixture
def unique_player_payload():
    """Generate a unique payload for creating a player."""
    squad_number = random_int()
    payload = {
        "firstName": random_string(),
        "lastName": random_string(),
        "squadNumber": squad_number,
        "position": random_string(),
    }
    return payload


def test_put_idempotent(unique_player_payload):
    """
    The system shall produce the same terminal state when PUT is repeated with an identical payload for the same playerId.
    """
    # 1. Create a new player
    create_resp = requests.post(
        f"{BASE_URL}/players/",
        json=unique_player_payload,
        timeout=TIMEOUT,
    )
    assert create_resp.status_code == 201, f"Expected 201 Created, got {create_resp.status_code}"
    created_player = create_resp.json()
    squad_number = unique_player_payload["squadNumber"]

    # 2. First PUT with identical payload
    put_resp1 = requests.put(
        f"{BASE_URL}/players/squadnumber/{squad_number}",
        json=unique_player_payload,
        timeout=TIMEOUT,
    )
    assert put_resp1.status_code == 204, f"Expected 204 No Content, got {put_resp1.status_code}"

    # 3. GET after first PUT
    get_resp1 = requests.get(
        f"{BASE_URL}/players/squadnumber/{squad_number}",
        timeout=TIMEOUT,
    )
    assert get_resp1.status_code == 200, f"Expected 200 OK, got {get_resp1.status_code}"
    state_after_first_put = get_resp1.json()

    # 4. Second PUT with the same payload
    put_resp2 = requests.put(
        f"{BASE_URL}/players/squadnumber/{squad_number}",
        json=unique_player_payload,
        timeout=TIMEOUT,
    )
    assert put_resp2.status_code == 204, f"Expected 204 No Content, got {put_resp2.status_code}"

    # 5. GET after second PUT
    get_resp2 = requests.get(
        f"{BASE_URL}/players/squadnumber/{squad_number}",
        timeout=TIMEOUT,
    )
    assert get_resp2.status_code == 200, f"Expected 200 OK, got {get_resp2.status_code}"
    state_after_second_put = get_resp2.json()

    # 6. Assert terminal state is identical
    assert (
        state_after_first_put == state_after_second_put
    ), "Terminal state differs after repeated PUT with identical payload"

    # 7. Clean up: delete the player
    delete_resp = requests.delete(
        f"{BASE_URL}/players/squadnumber/{squad_number}",
        timeout=TIMEOUT,
    )
    assert delete_resp.status_code == 204, f"Expected 204 No Content on delete, got {delete_resp.status_code}"
