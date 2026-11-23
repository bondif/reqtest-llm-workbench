import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_post_players_invalid_id_returns_422():
    """
    Verify that POST /players/ returns HTTP 422 when the supplied 'id' is not an integer.
    """
    url = f"{BASE_URL}/players/"

    # Payload with a non‑integer id. The OpenAPI spec does not define other required fields,
    # so we only include 'id' here. If the service requires additional fields, this test
    # may need to be extended accordingly.
    payload = {
        "id": "not-an-integer"
    }

    response = requests.post(url, json=payload, timeout=TIMEOUT)

    # The requirement explicitly states that a 422 status code must be returned for this case.
    assert response.status_code == 422, f"Expected status code 422, got {response.status_code}"
