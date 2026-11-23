import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

@pytest.fixture(scope="module")
def session():
    """Create a requests session for reuse across tests."""
    with requests.Session() as s:
        yield s

def test_limit_parameter_exceeds_max_returns_422(session):
    """
    Verify that the service returns HTTP 422 when the `limit` query parameter
    exceeds the maximum allowed value.

    The exact endpoint that accepts a `limit` parameter is not documented in the
    provided OpenAPI specification (which is empty).  Based on common REST
    conventions, we assume an endpoint like `/items` that supports a `limit`
    query parameter.  Adjust the `endpoint` variable if the actual service uses
    a different path.
    """
    # Uncertainty: endpoint path is assumed; replace with the correct path if needed.
    endpoint = "/items"

    # Use a deliberately large limit value that is expected to exceed the service's maximum.
    # The specific maximum is not documented, so we choose a value that is unlikely to be valid.
    params = {"limit": 9999999}

    url = f"{BASE_URL}{endpoint}"
    response = session.get(url, params=params, timeout=20)

    # The requirement explicitly states that the response must be HTTP 422 in this case.
    assert response.status_code == 422, f"Expected status code 422, got {response.status_code}"
