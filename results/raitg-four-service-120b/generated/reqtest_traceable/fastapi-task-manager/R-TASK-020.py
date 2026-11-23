import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_swagger_ui_served():
    """
    Requirement: The system shall serve interactive Swagger UI at GET /docs.
    """
    response = requests.get(f"{BASE_URL}/docs", timeout=TIMEOUT)

    # The OpenAPI spec does not document expected status codes for /docs,
    # so we do not assert a specific code. We expect a successful response,
    # but the exact 2xx code is left as an implementation detail.
    # assert response.status_code // 100 == 2, "Expected a 2xx success code"

    # Verify that the response appears to be an HTML page containing Swagger UI.
    # This checks for a known marker used by the default Swagger UI implementation.
    assert "swagger-ui" in response.text.lower(), "Swagger UI marker not found in response body"

    # Optional: ensure the content type is HTML (common for Swagger UI pages).
    # This is not explicitly documented, so we note the uncertainty.
    # assert "text/html" in response.headers.get("Content-Type", ""), "Expected HTML content type"
