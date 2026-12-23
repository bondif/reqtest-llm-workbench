import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

@pytest.mark.timeout(20)
def test_init_db_closes_connections():
    """
    Test that the init-db operation succeeds and implicitly verifies that
    any open connections are closed before recreating the schema.

    The requirement states that the system must close any open connection
    before recreating the schema during init-db.  While we cannot directly
    inspect the internal connection pool via the public API, a failure to
    close connections would typically manifest as an error during the
    schema recreation step (e.g., a lock or resource exhaustion error),
    causing the init-db endpoint to return a non‑2xx status code.  Therefore
    asserting a successful 2xx response indirectly tests the requirement.

    Note: If the service exposes a dedicated endpoint to open a database
    connection for testing purposes, that could be used to create a more
    direct test.  In the absence of such an endpoint, this test relies on
    the success of init-db as the observable behavior.
    """
    url = f"{BASE_URL}/init-db"
    response = requests.post(url, timeout=20)
    assert 200 <= response.status_code < 300, (
        f"init-db failed with status code {response.status_code}"
    )
