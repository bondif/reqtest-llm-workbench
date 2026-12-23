import time
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_health_endpoint_latency_and_response():
    """
    Test that the health endpoint responds quickly (<1s), returns HTTP 200,
    and provides a JSON payload containing {"status": "ok"}.
    """
    url = f"{BASE_URL}/health/"
    start = time.perf_counter()
    try:
        response = requests.get(url, timeout=20)
    except requests.RequestException as e:
        pytest.fail(f"Health endpoint not reachable: {e}")
    elapsed = time.perf_counter() - start

    # Latency requirement: sub-second
    assert elapsed < 1.0, f"Health endpoint latency {elapsed:.3f}s exceeds 1 second"

    # Status code requirement
    assert response.status_code == 200, f"Expected status 200, got {response.status_code}"

    # JSON payload requirement
    try:
        data = response.json()
    except ValueError:
        pytest.fail("Health endpoint did not return JSON")

    assert isinstance(data, dict), f"Health response JSON is not a dict: {data}"
    assert "status" in data, f"Health response JSON missing 'status' key: {data}"
    assert data["status"] == "ok", f"Health response status not 'ok': {data}"
