import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_docs_serves_swagger_ui():
    """
    The system shall serve interactive Swagger UI documentation at GET /docs.
    """
    url = f"{BASE_URL}/docs"
    response = requests.get(url, timeout=20)

    # Assert that the request succeeded with a 200 OK status code
    assert response.status_code == 200, f"Expected status 200, got {response.status_code}"

    # Assert that the response is HTML content
    content_type = response.headers.get("Content-Type", "")
    assert "text/html" in content_type, f"Expected HTML content, got {content_type}"

    # Assert that the page contains the Swagger UI interface.
    # FastAPI's default docs page includes the string "Swagger UI" in the HTML.
    # If the implementation changes to ReDoc or another UI, this assertion may need to be updated.
    # The presence of "Swagger UI" is a minimal indicator that the interactive docs are served.
    assert "Swagger UI" in response.text, "Swagger UI interface not found in /docs response"

    # Optional: check for the presence of the OpenAPI spec link
    # This is not strictly required by the specification but provides additional confidence.
    assert "OpenAPI" in response.text, "OpenAPI spec link not found in /docs response"

# Note: If the service uses a different UI (e.g., ReDoc) or the docs endpoint is
# protected or renamed, this test will fail. Adjust the assertions accordingly.
