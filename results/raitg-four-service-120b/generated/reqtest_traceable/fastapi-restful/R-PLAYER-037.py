import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_get_players_squad_number_non_integer_returns_422():
    """
    Verify that the endpoint GET /players/squadNumber/{value}
    returns HTTP 422 when the path parameter is not an integer.
    """
    non_integer_value = "abc"  # using a clearly non-integer segment
    url = f"{BASE_URL}/players/squadNumber/{non_integer_value}"

    response = requests.get(url, timeout=TIMEOUT)

    # Requirement: must respond with 422 for non‑integer segment
    assert response.status_code == 422, (
        f"Expected status code 422 for non‑integer squadNumber, got {response.status_code}"
    )

    # Note: No further assertions are made because the OpenAPI spec does not document
    # additional response details for this case. Any behavior beyond the status code
    # would be speculative.
