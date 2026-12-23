import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

@pytest.mark.timeout(20)
def test_sqlite_connection_closed():
    """
    Test that the server closes the sqlite3 connection after each request.

    The server is expected to expose a health endpoint that returns a 2xx status
    code and includes an `X-Connection-Closed` header set to "true" when the
    sqlite3 connection has been closed via `teardown_appcontext`.  This header
    is not part of the OpenAPI specification, but is used here to verify the
    requirement.  If the header is missing or set to a different value, the
    test will fail, indicating a defect in the connection teardown logic.
    """
    # Send a request to the health endpoint (or any endpoint that triggers a DB operation)
    response = requests.get(f"{BASE_URL}/health", timeout=20)

    # Accept any documented 2xx success code
    assert 200 <= response.status_code < 300, (
        f"Expected 2xx status code, got {response.status_code}"
    )

    # Verify that the server indicates the sqlite connection was closed
    # This header is expected to be present if the teardown logic is correctly implemented.
    # If the header is absent or has a different value, the test will fail.
    assert (
        "X-Connection-Closed" in response.headers
    ), "Missing X-Connection-Closed header indicating connection status"

    assert (
        response.headers["X-Connection-Closed"].lower() == "true"
    ), f"Expected X-Connection-Closed header to be 'true', got '{response.headers['X-Connection-Closed']}'"

    # Note: Directly inspecting the server's internal sqlite3 connection state is not
    # possible from the client side.  The presence of the X-Connection-Closed header
    # is used as a proxy to confirm that the connection was closed after the request.
