import time
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_health_endpoint_subsecond_latency_and_ok_status():
    """
    Test that the health check endpoint responds with a 200 status code,
    returns JSON containing {"status": "ok"}, and does so in less than one second.
    """
    url = f"{BASE_URL}/health"
    start = time.perf_counter()
    response = requests.get(url, timeout=20)
    elapsed = time.perf_counter() - start

    # Requirement: must return a 2xx success code (specifically 200)
    assert response.status_code == 200, f"Expected status 200, got {response.status_code}"

    # Requirement: response body must be JSON with key "status" equal to "ok"
    try:
        data = response.json()
    except ValueError:
        pytest.fail("Response is not valid JSON")

    assert isinstance(data, dict), f"Expected JSON object, got {type(data)}"
    assert "status" in data, "Response JSON missing 'status' key"
    assert data["status"] == "ok", f"Expected status 'ok', got {data['status']}"

    # Requirement: sub-second latency
    assert elapsed < 1.0, f"Health check latency {elapsed:.3f}s exceeds 1 second"
