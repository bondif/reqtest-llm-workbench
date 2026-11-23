import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def is_success_status(code: int) -> bool:
    """Return True for any documented successful 2xx status code.
    Since the OpenAPI spec is empty, we accept any 2xx response."""
    return 200 <= code < 300


@pytest.fixture(scope="session")
def service_up():
    """Ensure the service is reachable before running tests."""
    try:
        resp = requests.get(BASE_URL, timeout=TIMEOUT)
    except Exception as exc:
        pytest.fail(f"Could not reach service at {BASE_URL}: {exc}")
    assert is_success_status(resp.status_code), f"Unexpected status {resp.status_code}"
    return resp


def test_players_table_created_on_startup(service_up):
    """
    Requirement: The system shall create the players table via SQLAlchemy metadata
    at application startup if it does not exist.

    Since the OpenAPI specification provides no endpoint to inspect the database
    schema, we cannot directly verify the existence of the table via HTTP.
    However, a conforming service should start without error and respond
    successfully to a basic request, implying that startup routines (including
    metadata table creation) have executed.

    If the service fails to create the required table, it is likely to raise an
    error during startup, causing the request to this root endpoint to fail
    (e.g., with a 5xx status). Therefore we assert that the response is a
    successful 2xx code.
    """
    # The fixture `service_up` already performed the request and basic check.
    # Re‑assert here for clarity.
    resp = service_up
    assert is_success_status(resp.status_code), (
        f"Service did not start successfully; received status {resp.status_code}"
    )
    # NOTE: Direct verification of the 'players' table would require database
    # access, which is not defined in the provided specification. If such an
    # endpoint becomes available, this test should be extended to query the
    # schema explicitly.
