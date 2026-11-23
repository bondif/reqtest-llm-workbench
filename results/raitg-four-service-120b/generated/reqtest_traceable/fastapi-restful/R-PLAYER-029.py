import uuid
import json

import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def _json_or_text(resp: requests.Response):
    """
    Return the JSON body if possible, otherwise the raw text.
    """
    try:
        return resp.json()
    except ValueError:
        return resp.text


@pytest.fixture(scope="module")
def player_id():
    """Generate a unique player identifier for the test run."""
    return str(uuid.uuid4())


@pytest.fixture(scope="module")
def payload():
    """
    Provide a deterministic payload for the PUT operation.
    The exact schema is unknown (no OpenAPI spec), so we use a simple example.
    """
    return {
        "name": "Test Player",
        "score": 42,
        "attributes": {
            "level": 3,
            "experience": 1500
        }
    }


def test_put_idempotent_same_payload(player_id, payload):
    """
    The system shall produce the same terminal state when PUT is repeated with an
    identical payload for the same playerId.
    """
    url = f"{BASE_URL}/players/{player_id}"  # Uncertainty: endpoint path may differ.

    # First PUT
    resp1 = requests.put(url, json=payload, timeout=TIMEOUT)
    # Second PUT with identical payload
    resp2 = requests.put(url, json=payload, timeout=TIMEOUT)

    # Assert both responses are successful (any 2xx code)
    assert 200 <= resp1.status_code < 300, f"First PUT returned non‑2xx status: {resp1.status_code}"
    assert 200 <= resp2.status_code < 300, f"Second PUT returned non‑2xx status: {resp2.status_code}"

    # Assert the status codes are the same (idempotent operation should not change the code)
    assert resp1.status_code == resp2.status_code, (
        f"Status codes differ between repeated PUTs: {resp1.status_code} vs {resp2.status_code}"
    )

    # Compare the terminal state returned in the response bodies.
    body1 = _json_or_text(resp1)
    body2 = _json_or_text(resp2)

    assert body1 == body2, (
        "Terminal state differs between repeated PUTs with identical payload.\n"
        f"First response body: {json.dumps(body1, indent=2)}\n"
        f"Second response body: {json.dumps(body2, indent=2)}"
    )
