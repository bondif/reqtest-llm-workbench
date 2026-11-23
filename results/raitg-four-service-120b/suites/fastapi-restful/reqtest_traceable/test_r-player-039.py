import time
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
HEALTH_ENDPOINT = f"{BASE_URL}/health/"

@pytest.fixture(scope="module")
def session():
    """Create a single requests session for the module."""
    with requests.Session() as s:
        yield s

def test_health_endpoint_latency(session):
    """
    Verify that GET /health/ responds in under one second.

    The requirement states sub-second latency; no other behavior is documented,
    so we only assert the timing constraint.
    """
    start = time.monotonic()
    response = session.get(HEALTH_ENDPOINT, timeout=20)
    elapsed = time.monotonic() - start

    # Ensure the request completed without raising (timeout would raise an exception)
    assert response is not None, "No response received from /health/"

    # Requirement: sub-second latency
    assert elapsed < 1.0, f"Latency too high: {elapsed:.3f}s (must be < 1.0s)"

    # Uncertainty: the requirement mentions "no external dependencies required",
    # but without explicit documentation we cannot assert on that aspect.
