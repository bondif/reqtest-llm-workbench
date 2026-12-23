import pytest
import requests

BASE_URL = "http://testserver"

def test_limit_exceeds_max_returns_422():
    """
    The system shall respond with HTTP 422 when the limit parameter exceeds the maximum allowed.
    """
    # Use a large limit value that is likely to exceed the maximum allowed by the service.
    # The exact maximum is not specified in the OpenAPI spec, so we assume 1,000,000 is too high.
    # If the service accepts larger values, this test will fail, indicating a defect.
    large_limit = 1_000_000
    response = requests.get(
        f"{BASE_URL}/tasks/",
        params={"limit": large_limit},
        timeout=20
    )
    assert response.status_code == 422, (
        f"Expected status code 422 for limit={large_limit}, "
        f"but got {response.status_code} with body: {response.text}"
    )
