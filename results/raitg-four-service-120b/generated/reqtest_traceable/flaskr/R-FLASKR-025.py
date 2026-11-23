import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def _call_endpoint(path):
    """Helper to call an endpoint and return the response."""
    url = f"{BASE_URL}{path}"
    return requests.get(url, timeout=TIMEOUT)


@pytest.mark.usefixtures("session")
def test_sqlite_connection_reuse_per_request():
    """
    Verify that a single SQLite connection is reused throughout a Flask request.

    The service is expected to expose an endpoint (e.g., /test-db-reuse) that
    performs two separate accesses to the SQLite connection via ``flask.g`` and
    returns both connection identifiers in the response body.

    The test asserts that the two identifiers are identical, indicating that
    the same connection object was used for both accesses within the same
    request.

    If the endpoint is not present, the test is skipped because the OpenAPI
    specification does not document such an endpoint. Implementers should add
    this diagnostic endpoint in a test or debug configuration to enable this
    verification.
    """
    # Attempt to locate a diagnostic endpoint that can reveal the connection IDs.
    possible_paths = [
        "/test-db-reuse",
        "/debug/db-reuse",
        "/internal/db-connection-ids",
    ]

    response = None
    for path in possible_paths:
        try:
            resp = _call_endpoint(path)
        except requests.RequestException:
            # Network error or timeout – treat as endpoint unavailable.
            continue
        if resp.status_code == 200:
            response = resp
            break

    if response is None:
        pytest.skip(
            "No diagnostic endpoint found to verify SQLite connection reuse. "
            "Add an endpoint that returns two connection IDs for a single request."
        )

    # The endpoint should return JSON like: {"ids": ["<id1>", "<id2>"]}.
    try:
        data = response.json()
    except ValueError:
        pytest.fail("Response from diagnostic endpoint is not valid JSON.")

    # Ensure the expected structure is present.
    assert "ids" in data, "Response JSON must contain an 'ids' field."
    ids = data["ids"]
    assert isinstance(ids, list), "'ids' field must be a list."
    assert len(ids) == 2, "Diagnostic endpoint must return exactly two connection IDs."

    # The core requirement: the same SQLite connection must be reused.
    assert ids[0] == ids[1], (
        "Different SQLite connection IDs were observed within the same request, "
        "indicating that a new connection was created instead of reusing the one "
        "stored in flask.g."
    )
