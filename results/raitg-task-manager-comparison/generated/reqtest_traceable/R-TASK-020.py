import requests
import pytest

BASE_URL = "http://testserver"

def test_swagger_ui_served():
    """The system shall serve interactive Swagger UI at GET /docs."""
    url = f"{BASE_URL}/docs"
    response = requests.get(url, timeout=20)

    # Assert that the request succeeded with a 2xx status code
    assert response.status_code == 200, f"Expected status code 200, got {response.status_code}"

    # Assert that the response is HTML content
    content_type = response.headers.get("Content-Type", "")
    assert content_type.startswith("text/html"), (
        f"Expected Content-Type to start with 'text/html', got '{content_type}'"
    )

    # Assert that the body contains the Swagger UI identifier
    # This is a minimal check that the UI is present and interactive
    assert "Swagger UI" in response.text, "Response body does not contain 'Swagger UI'"

    # Optional: ensure that the UI includes the swagger-ui script
    # This is not strictly required by the spec but helps catch a non-interactive UI
    assert "swagger-ui-bundle.js" in response.text, (
        "Response body does not contain reference to 'swagger-ui-bundle.js'"
    )
