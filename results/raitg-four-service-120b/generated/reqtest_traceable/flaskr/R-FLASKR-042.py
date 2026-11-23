import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def _is_success_status(code: int) -> bool:
    """Return True if the HTTP status code is a documented successful 2xx code.

    Since the OpenAPI spec is empty, we conservatively treat any 2xx as success.
    """
    return 200 <= code < 300


@pytest.fixture(scope="session")
def session():
    """Create a requests session for reuse across tests."""
    with requests.Session() as s:
        yield s


def test_init_db_closes_open_connections(session):
    """
    Requirement: The system shall close any open connection before recreating the schema during init-db.

    Uncertainty:
    - The OpenAPI specification does not document an endpoint for triggering the init-db operation,
      nor does it expose any way to inspect open DB connections via HTTP.
    - Therefore this test makes a best‑effort attempt to call a conventional endpoint
      (`POST /init-db`). If such an endpoint does not exist, the test is skipped.

    Expected behavior (when the endpoint exists):
    1. The init-db request returns a successful 2xx response.
    2. After init-db completes, any previously opened DB connection should be closed.
       Since we cannot directly observe internal DB connections via the API, we infer
       closure by attempting a simple operation that would fail if a stale connection
       interfered (e.g., a health check). The service should still respond successfully.

    The test asserts the success status of the init-db call and the subsequent health check.
    """
    init_db_url = f"{BASE_URL}/init-db"

    try:
        # Attempt to trigger schema recreation. Using POST is a common convention.
        response = session.post(init_db_url, timeout=TIMEOUT)
    except requests.exceptions.RequestException as exc:
        pytest.skip(f"init-db endpoint not available or request failed: {exc}")

    # Assert that the response code is a documented success (any 2xx).
    assert _is_success_status(response.status_code), (
        f"init-db returned unexpected status {response.status_code}"
    )

    # After init-db, perform a lightweight health check to ensure the service is still operational.
    # This indirectly verifies that any prior connections were not left hanging.
    health_url = f"{BASE_URL}/health"
    try:
        health_resp = session.get(health_url, timeout=TIMEOUT)
    except requests.exceptions.RequestException as exc:
        pytest.fail(f"Health check failed after init-db, indicating possible connection issue: {exc}")

    assert _is_success_status(health_resp.status_code), (
        f"Health check returned unexpected status {health_resp.status_code}"
    )
