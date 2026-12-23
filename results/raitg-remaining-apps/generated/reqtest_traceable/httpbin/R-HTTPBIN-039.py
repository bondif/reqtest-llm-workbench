import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_options_response_contains_cors_headers():
    """
    The system shall respond to OPTIONS requests with appropriate
    Access-Control-Allow-Methods and Access-Control-Allow-Headers.
    """
    # Send an OPTIONS request to the root endpoint.
    # A timeout of 20 seconds ensures the test does not hang indefinitely.
    response = requests.options(BASE_URL, timeout=20)

    # The response status code must be a successful 2xx code.
    assert 200 <= response.status_code < 300, (
        f"Expected 2xx status code, got {response.status_code}"
    )

    # Retrieve the CORS headers from the response.
    allow_methods = response.headers.get("Access-Control-Allow-Methods")
    allow_headers = response.headers.get("Access-Control-Allow-Headers")

    # The headers must be present in the response.
    assert allow_methods is not None, (
        "Access-Control-Allow-Methods header is missing from the OPTIONS response"
    )
    assert allow_headers is not None, (
        "Access-Control-Allow-Headers header is missing from the OPTIONS response"
    )

    # The header values must be non-empty strings.
    # The exact values are not specified by the requirement, so we only check
    # that they contain at least one non-whitespace character.
    assert isinstance(allow_methods, str) and allow_methods.strip(), (
        "Access-Control-Allow-Methods header is empty or not a string"
    )
    assert isinstance(allow_headers, str) and allow_headers.strip(), (
        "Access-Control-Allow-Headers header is empty or not a string"
    )

    # Optional: ensure that the header values contain at least one comma or space,
    # indicating a list of methods/headers. This is a minimal check and does not
    # enforce any specific content.
    assert "," in allow_methods or " " in allow_methods, (
        "Access-Control-Allow-Methods header does not appear to contain a list"
    )
    assert "," in allow_headers or " " in allow_headers, (
        "Access-Control-Allow-Headers header does not appear to contain a list"
    )

    # Note: The exact set of allowed methods and headers is not defined in the
    # OpenAPI specification provided, so the test only verifies presence and
    # non-emptiness of the headers. If the service is required to return
    # specific values, additional assertions should be added here.
