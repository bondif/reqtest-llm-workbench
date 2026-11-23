import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

# NOTE: The OpenAPI specification provided is empty, so the exact endpoint
# and required payload fields for creating a Player are not documented.
# The test assumes a conventional REST endpoint at POST /players.
# Adjust `endpoint` and payload fields as necessary to match the actual API.
ENDPOINT = "/players"


def test_player_empty_first_name_returns_422():
    """
    The system shall respond with HTTP 422 when the Player payload contains an empty firstName.
    """
    url = f"{BASE_URL}{ENDPOINT}"
    payload = {
        "firstName": "",          # Empty firstName as per requirement
        "lastName": "Doe",        # Example of another field; adjust if needed
        # Add other required fields here if the API demands them.
    }

    try:
        response = requests.post(url, json=payload, timeout=20)
    except requests.RequestException as exc:
        pytest.fail(f"Request to {url} failed: {exc}")

    assert response.status_code == 422, (
        f"Expected HTTP 422 for empty firstName, got {response.status_code}. "
        f"Response body: {response.text}"
    )
