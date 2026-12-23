import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_root_response_has_cors_header():
    """Verify that the root endpoint includes the required CORS header."""
    resp = requests.get(f"{BASE_URL}/", timeout=20)
    # The root endpoint should return a successful 2xx status code.
    assert 200 <= resp.status_code < 300, f"Unexpected status code {resp.status_code}"
    assert resp.headers.get("Access-Control-Allow-Origin") == "*", (
        "Missing or incorrect Access-Control-Allow-Origin header on root response"
    )

def test_nonexistent_endpoint_has_cors_header():
    """Verify that even a 404 response includes the required CORS header."""
    resp = requests.get(f"{BASE_URL}/nonexistent-endpoint", timeout=20)
    # A non-existent endpoint should return a 404 status code (or another error code).
    assert resp.status_code == 404, f"Unexpected status code {resp.status_code}"
    assert resp.headers.get("Access-Control-Allow-Origin") == "*", (
        "Missing or incorrect Access-Control-Allow-Origin header on 404 response"
    )

# Note: If the service provides additional endpoints (e.g., /health, /api),
# similar tests can be added to ensure the CORS header is present on those responses as well.
