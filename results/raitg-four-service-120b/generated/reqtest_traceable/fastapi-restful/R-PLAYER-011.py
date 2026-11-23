import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"


def test_put_player_id_mismatch_returns_400():
    """
    Verify that the service returns HTTP 400 when the playerId in the URL path
    does not match the 'id' field in the JSON body of a PUT request.
    """
    # Unique test data: path playerId differs from body id
    path_player_id = 12345
    body_player_id = 67890  # intentionally mismatched

    url = f"{BASE_URL}/players/{path_player_id}"
    payload = {
        "id": body_player_id,
        # other required fields could be added here if known;
        # they are omitted because the OpenAPI spec is empty.
    }

    # Perform the request with a finite timeout to avoid hanging tests
    response = requests.put(url, json=payload, timeout=20)

    # The requirement explicitly states that a mismatch must result in HTTP 400.
    assert response.status_code == 400, (
        f"Expected status code 400 for mismatched playerId, got {response.status_code}"
    )
