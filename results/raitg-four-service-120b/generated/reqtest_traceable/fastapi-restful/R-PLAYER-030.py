import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def create_player(player_id: str) -> requests.Response:
    """
    Attempt to create a player. The exact endpoint and payload are not documented
    in the provided OpenAPI spec, so this implementation assumes a conventional
    POST /players endpoint that accepts a JSON body with at least a ``playerId``.
    Adjust the URL or payload as needed for the actual service.
    """
    url = f"{BASE_URL}/players"
    payload = {"playerId": player_id, "name": "Test Player"}
    return requests.post(url, json=payload, timeout=TIMEOUT)


def delete_player(player_id: str) -> requests.Response:
    """
    Delete a player by ID. The endpoint is assumed to be DELETE /players/{playerId}.
    """
    url = f"{BASE_URL}/players/{player_id}"
    return requests.delete(url, timeout=TIMEOUT)


@pytest.fixture(scope="function")
def fresh_player_id():
    """
    Provide a unique playerId for each test invocation.
    """
    return str(uuid.uuid4())


def test_delete_player_second_call_returns_404(fresh_player_id):
    player_id = fresh_player_id

    # Step 1: Ensure the player exists before deletion.
    # The creation request may succeed with various 2xx codes; we only require it not to be a 404.
    create_resp = create_player(player_id)
    assert create_resp.status_code < 400, (
        f"Failed to create player {player_id}. "
        f"Received status {create_resp.status_code} with body: {create_resp.text}"
    )

    # Step 2: First DELETE call – the requirement does not specify the expected status,
    # only that subsequent calls must be 404. We therefore accept any non‑404 response.
    first_del_resp = delete_player(player_id)
    assert first_del_resp.status_code != 404, (
        f"First DELETE unexpectedly returned 404 for player {player_id}. "
        f"Response body: {first_del_resp.text}"
    )

    # Step 3: Second DELETE call – must return HTTP 404 according to the requirement.
    second_del_resp = delete_player(player_id)
    assert second_del_resp.status_code == 404, (
        f"Second DELETE did not return 404 for player {player_id}. "
        f"Received status {second_del_resp.status_code} with body: {second_del_resp.text}"
    )

    # Optional: Verify that a third DELETE also returns 404 (subsequent calls).
    third_del_resp = delete_player(player_id)
    assert third_del_resp.status_code == 404, (
        f"Third DELETE did not return 404 for player {player_id}. "
        f"Received status {third_del_resp.status_code} with body: {third_del_resp.text}"
    )
