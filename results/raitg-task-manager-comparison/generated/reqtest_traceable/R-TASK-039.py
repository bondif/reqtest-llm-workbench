import pytest
import requests

BASE_URL = "http://testserver"

@pytest.fixture
def base_url():
    return BASE_URL

def test_no_throttling_under_60_per_min(base_url):
    """
    The system shall not throttle single-client request rates below 60/min.
    This test sends 60 rapid GET requests to the root endpoint and verifies
    that none of them are throttled.  A throttled response would typically
    be a 429 status code, but this is not documented in the OpenAPI spec.
    We therefore assert that all responses are 200 OK, which is the
    documented success code for the root endpoint.
    """
    endpoint = f"{base_url}/"
    responses = []

    for _ in range(60):
        resp = requests.get(endpoint, timeout=20)
        responses.append(resp)

    # Assert that every response is successful (200 OK)
    for idx, resp in enumerate(responses, start=1):
        assert resp.status_code == 200, (
            f"Request {idx} returned unexpected status code {resp.status_code}"
        )

    # Note: If the service uses a different status code to indicate throttling
    # (e.g., 429 Too Many Requests), this test would need to be updated
    # accordingly.  The current assertion relies on the documented 200 OK
    # response for the root endpoint.
