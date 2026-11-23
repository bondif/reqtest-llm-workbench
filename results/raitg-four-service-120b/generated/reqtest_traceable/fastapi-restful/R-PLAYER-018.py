import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_swagger_ui_serves_interactive_documentation():
    """
    Requirement: The system shall serve interactive Swagger UI documentation at GET /docs.
    """
    url = f"{BASE_URL}/docs"
    response = requests.get(url, timeout=TIMEOUT)

    # Assert that the request succeeded with any 2xx status code.
    # The OpenAPI spec does not document response codes for this endpoint,
    # so we accept any successful 2xx code as per the requirement.
    assert 200 <= response.status_code < 300, f"Expected 2xx status code, got {response.status_code}"

    # Assert that the response appears to be an HTML page.
    # Swagger UI is typically served as HTML; this check is based on common practice.
    content_type = response.headers.get("Content-Type", "")
    assert "text/html" in content_type.lower(), f"Expected 'text/html' Content-Type, got '{content_type}'"

    # Assert that the page contains evidence of Swagger UI.
    # The exact markup may vary, but the presence of the string 'swagger-ui' (case‑insensitive)
    # is a reliable indicator of the interactive documentation.
    assert "swagger-ui" in response.text.lower(), "Response does not contain expected Swagger UI marker"
