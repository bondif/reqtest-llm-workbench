import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_get_player_by_squad_number():
    """
    Verify that GET /players/squadNumber/{squadNumber} returns a successful response
    and (if present) includes the requested squad number in the payload.
    """
    # Unique test data: choose a squad number that is unlikely to clash with other tests.
    squad_number = 42

    url = f"{BASE_URL}/players/squadNumber/{squad_number}"
    response = requests.get(url, timeout=TIMEOUT)

    # The OpenAPI spec does not document exact success codes, so accept any 2xx response.
    assert 200 <= response.status_code < 300, f"Expected 2xx response, got {response.status_code}"

    # If the service returns JSON, attempt to verify that the squad number is echoed back.
    # This check is based on reasonable expectation but is not documented in the spec,
    # so we treat a missing field as non‑critical (no assertion failure).
    try:
        data = response.json()
    except ValueError:
        # Response is not JSON; nothing further to assert.
        return

    # Uncertainty: the exact JSON schema is not defined in the OpenAPI spec.
    # If the payload contains a 'squadNumber' field, it should match the request.
    if isinstance(data, dict) and "squadNumber" in data:
        assert data["squadNumber"] == squad_number, (
            f"Response squadNumber {data['squadNumber']} does not match requested {squad_number}"
        )
    # If the payload is a list or does not contain the field, we cannot make further assertions.
