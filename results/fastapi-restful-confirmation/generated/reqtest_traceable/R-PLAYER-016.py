import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_health_endpoint():
    """
    The system shall respond to GET /health/ with HTTP 200 and a JSON body
    containing {"status":"ok"}.
    """
    url = f"{BASE_URL}/health/"
    response = requests.get(url, timeout=20)

    # Assert the HTTP status code is 200
    assert response.status_code == 200, f"Expected status code 200, got {response.status_code}"

    # Assert the response body is valid JSON
    try:
        data = response.json()
    except ValueError:
        pytest.fail("Response is not valid JSON")

    # Assert the JSON body is a dictionary
    assert isinstance(data, dict), f"Expected JSON object, got {type(data)}"

    # Assert the 'status' key exists
    assert "status" in data, "Response JSON missing 'status' key"

    # Assert the value of 'status' is 'ok'
    assert data["status"] == "ok", f"Expected status 'ok', got {data['status']}"
