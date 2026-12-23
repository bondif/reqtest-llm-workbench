import pytest
import requests

BASE_URL = "http://testserver"
# The OpenAPI specification provided in the test context does not list any paths.
# For the purpose of this test, we assume that the service exposes a health-check
# endpoint at "/health" which is commonly available on many services.  This
# assumption is noted here as an uncertainty; if the endpoint does not exist,
# the test will fail, indicating that the service does not provide a suitable
# operation to exercise the throttling requirement.
ENDPOINT = "/health"

@pytest.mark.timeout(120)  # Ensure the entire test does not hang indefinitely
def test_no_throttle_under_60_requests():
    """
    Verify that the system does not throttle a single client when making
    60 requests per minute.  The test sends 60 rapid GET requests to the
    health-check endpoint and asserts that none of the responses indicate
    throttling (HTTP 429) and that all responses are successful (2xx).
    """
    url = f"{BASE_URL}{ENDPOINT}"
    responses = []
    for i in range(60):
        try:
            resp = requests.get(url, timeout=20)
            responses.append(resp)
        except requests.RequestException as e:
            pytest.fail(f"Request {i+1} failed with exception: {e}")

    # Assert that no response indicates throttling
    throttled_responses = [r for r in responses if r.status_code == 429]
    assert not throttled_responses, (
        f"Throttling detected: {len(throttled_responses)} responses returned 429"
    )

    # Assert that all responses are successful (any 2xx status code)
    non_successful = [r for r in responses if not (200 <= r.status_code < 300)]
    assert not non_successful, (
        f"Non-successful responses detected: {[r.status_code for r in non_successful]}"
    )
