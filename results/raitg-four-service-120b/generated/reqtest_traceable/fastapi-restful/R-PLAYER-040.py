import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"


def test_create_player_without_nickname():
    """
    The system shall accept POST /players/ payloads without a nickname field
    and treat nickname as optional.
    """
    # Payload intentionally omits the 'nickname' field.
    # Uncertainty: the OpenAPI spec does not document other required fields,
    # so we send an empty JSON object. If the service requires additional
    # fields, this test will fail, highlighting a potential mismatch with the
    # requirement that only the nickname is optional.
    payload = {}

    response = requests.post(f"{BASE_URL}/players/", json=payload, timeout=20)

    # Accept any documented successful 2xx response.
    # Since the OpenAPI spec is empty, we fall back to the generic 2xx range.
    assert 200 <= response.status_code < 300, (
        f"Expected a 2xx success status code, got {response.status_code}"
    )
