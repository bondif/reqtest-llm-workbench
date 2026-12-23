import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

@pytest.mark.parametrize(
    "squad_number",
    [
        -1,          # negative integer
        0,           # zero
        "abc",       # non‑numeric string
    ],
)
def test_create_player_with_invalid_squad_number_returns_422(squad_number):
    """
    The system shall respond with HTTP 422 when squadNumber is not a positive integer.
    """
    payload = {
        "firstName": "John",
        "lastName": "Doe",
        "squadNumber": squad_number,
        "position": "Forward",
    }

    response = requests.post(
        f"{BASE_URL}/players/",
        json=payload,
        timeout=20,  # finite per‑request timeout
    )

    assert (
        response.status_code == 422
    ), f"Expected 422 for squadNumber={squad_number}, got {response.status_code}"
    # The response body should contain a validation error detail, but the requirement
    # only specifies the status code, so we do not assert on the body content.
