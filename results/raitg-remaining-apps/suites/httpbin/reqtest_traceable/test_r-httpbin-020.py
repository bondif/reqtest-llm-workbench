import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

# Unique test data for this requirement
TEST_USER = "testuser"
TEST_PASS = "testpass"

@pytest.mark.timeout(20)
def test_basic_auth_missing_authorization_header():
    """
    The system shall respond with HTTP 401 when the Authorization header is entirely absent
    from a request to /basic-auth/<user>/<passwd>.
    """
    url = f"{BASE_URL}/basic-auth/{TEST_USER}/{TEST_PASS}"
    # No Authorization header is sent
    response = requests.get(url, timeout=20)

    # Traceability: assert that the response status code is 401 as required
    assert response.status_code == 401, (
        f"Expected 401 Unauthorized when Authorization header is missing, "
        f"but got {response.status_code}"
    )

    # Note: The OpenAPI spec does not document any other required response headers
    # for this scenario, so we do not assert on them. If the service returns a
    # different status code (e.g., 200 or 403), this test will fail, indicating a
    # defect in the implementation.
