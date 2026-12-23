import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_health_check():
    """
    Verify that the health check endpoint responds with HTTP 200 and a JSON body
    containing {"status": "ok"} as required by the specification.
    """
    url = f"{BASE_URL}/health/"
    # Use a finite timeout to avoid hanging tests
    response = requests.get(url, timeout=20)

    # Assert the HTTP status code is 200 as documented
    assert response.status_code == 200, f"Expected status 200, got {response.status_code}"

    # Assert the response is JSON and contains the expected key/value
    try:
        data = response.json()
    except ValueError:
        pytest.fail("Response is not valid JSON")

    assert isinstance(data, dict), f"Expected JSON object, got {type(data)}"
    assert "status" in data, "Response JSON missing 'status' key"
    assert data["status"] == "ok", f"Expected status 'ok', got {data['status']}"

    # Optional: verify content type is application/json
    content_type = response.headers.get("Content-Type", "")
    assert "application/json" in content_type, f"Expected 'application/json' content type, got '{content_type}'"
