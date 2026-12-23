import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_get_player_by_squad_number_non_integer_returns_422():
    """
    The system shall respond with HTTP 422 when GET /players/squadNumber/{value}
    receives a non‑integer segment.
    """
    non_integer_segment = "abc"  # arbitrary non‑integer value
    url = f"{BASE_URL}/players/squadnumber/{non_integer_segment}"
    response = requests.get(url, timeout=20)

    assert response.status_code == 422, (
        f"Expected status code 422 for non‑integer squad number, "
        f"got {response.status_code}"
    )
    # The OpenAPI spec indicates a 422 response contains a JSON body with
    # validation error details.  We assert the content type to ensure the
    # response is in the expected format.
    assert response.headers.get("content-type", "").startswith(
        "application/json"
    ), f"Expected JSON response for 422, got {response.headers.get('content-type')}"
