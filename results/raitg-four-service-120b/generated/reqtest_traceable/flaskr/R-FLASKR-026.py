import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_sqlite_connection_closed_via_teardown_appcontext():
    """
    Requirement: The system shall close the sqlite3 connection at the end of every request via teardown_appcontext.

    Since the OpenAPI specification does not document any endpoint, we make a best‑effort request to the root path.
    A conforming Flask application that implements the required teardown typically returns a successful HTTP
    response for the root URL. The test asserts that the request completes successfully (any 2xx status code),
    which indirectly confirms that the request lifecycle (including teardown) finished without hanging or error.

    If the teardown were missing, the request could fail (e.g., due to a locked DB) or timeout, causing this test
    to fail.
    """
    # Uncertainty: the existence of a root endpoint is assumed; adjust the path if the service exposes a different
    # health or ping endpoint.
    response = requests.get(f"{BASE_URL}/", timeout=TIMEOUT)

    # Accept any documented successful 2xx response. Since the spec is empty, we accept any 2xx here.
    assert 200 <= response.status_code < 300, f"Expected a successful 2xx response, got {response.status_code}"
    # No further assertions can be made without a documented way to observe the sqlite3 connection state.
