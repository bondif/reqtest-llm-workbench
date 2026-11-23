import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_get_headers_reflects_request_headers():
    """
    The system shall respond to GET /headers with a JSON object whose 'headers'
    field mirrors the request headers received.
    """
    # Unique test header to verify reflection
    test_header_name = "X-Test-Header"
    test_header_value = "test-value-123"

    # Prepare request headers
    request_headers = {
        test_header_name: test_header_value,
        "Accept": "application/json",
    }

    # Perform the request
    response = requests.get(
        f"{BASE_URL}/headers",
        headers=request_headers,
        timeout=TIMEOUT,
    )

    # Assert that the response is a successful 2xx code.
    # No explicit success codes are documented in the OpenAPI spec,
    # so we accept the conventional 200 OK.
    assert response.status_code == 200, f"Unexpected status code: {response.status_code}"

    # Parse JSON response
    try:
        data = response.json()
    except ValueError as e:
        pytest.fail(f"Response is not valid JSON: {e}")

    # Assert that the top‑level 'headers' field exists
    assert "headers" in data, "Response JSON does not contain a 'headers' field"

    # The service may normalize header names (e.g., capitalize each word).
    # Therefore we perform a case‑insensitive lookup.
    reflected_headers = {k.lower(): v for k, v in data["headers"].items()}

    # Assert that our test header is reflected with the exact value we sent
    assert reflected_headers.get(test_header_name.lower()) == test_header_value, (
        f"Header '{test_header_name}' not reflected correctly. "
        f"Expected '{test_header_value}', got '{reflected_headers.get(test_header_name.lower())}'"
    )
