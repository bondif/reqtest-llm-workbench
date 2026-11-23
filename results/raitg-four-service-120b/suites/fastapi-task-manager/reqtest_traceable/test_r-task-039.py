import pytest
import requests
import time

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds
REQUEST_COUNT = 60
THROTTLE_STATUS = 429  # HTTP Too Many Requests


def test_single_client_not_throttled_below_60_per_minute():
    """
    Verify that a single client can make at least 60 requests within a minute
    without receiving a throttling response (HTTP 429).
    """
    statuses = []
    start = time.monotonic()

    for i in range(REQUEST_COUNT):
        try:
            response = requests.get(BASE_URL, timeout=TIMEOUT)
        except requests.RequestException as exc:
            pytest.fail(f"Request {i + 1} raised an exception: {exc}")

        statuses.append(response.status_code)

        # Optional short pause to avoid overwhelming the test runner itself.
        # Not required by the requirement; kept minimal.
        # time.sleep(0.01)

    elapsed = time.monotonic() - start

    # Assert that none of the responses indicate throttling.
    throttled = [code for code in statuses if code == THROTTLE_STATUS]
    assert not throttled, (
        f"Received throttling status {THROTTLE_STATUS} for {len(throttled)} out of "
        f"{REQUEST_COUNT} requests."
    )

    # At least one successful 2xx response is expected to confirm the endpoint is reachable.
    # If the service documents other success codes, they would also be acceptable.
    success = any(200 <= code < 300 for code in statuses)
    assert success, "No successful 2xx response received from the service."

    # Ensure the 60 requests completed within roughly one minute.
    # Slight tolerance is allowed for network overhead.
    assert elapsed <= 70, (
        f"60 requests took {elapsed:.2f}s, which exceeds the expected ~60s window."
    )
