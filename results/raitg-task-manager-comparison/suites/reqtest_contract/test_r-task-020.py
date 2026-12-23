import requests
import pytest

BASE_URL = "http://testserver"

def test_swagger_ui_served():
    """The system shall serve interactive Swagger UI at GET /docs."""
    url = f"{BASE_URL}/docs"
    response = requests.get(url, timeout=20)
    assert response.status_code == 200, f"Expected 200 OK, got {response.status_code}"
    content_type = response.headers.get("Content-Type", "")
    assert "text/html" in content_type.lower(), f"Expected HTML content type, got {content_type}"
