import requests
import pytest

BASE_URL = "http://testserver"

def test_openapi_spec_served():
    url = f"{BASE_URL}/openapi.json"
    response = requests.get(url, timeout=20)
    assert response.status_code == 200, f"Expected 200 OK, got {response.status_code}"
    content_type = response.headers.get("Content-Type", "")
    assert "application/json" in content_type, f"Expected application/json content type, got {content_type}"
    try:
        data = response.json()
    except ValueError:
        pytest.fail("Response is not valid JSON")
    assert "openapi" in data, "Response JSON does not contain 'openapi' key"
    assert str(data["openapi"]).startswith("3."), f"OpenAPI version is not 3.x: {data['openapi']}"
    assert "paths" in data, "Response JSON does not contain 'paths' key"
