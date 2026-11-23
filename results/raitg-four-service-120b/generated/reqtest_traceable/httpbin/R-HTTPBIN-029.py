import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_get_cookies_returns_requested_cookies():
    """
    The system shall respond to GET /cookies with a JSON body listing all cookies present on the request.
    """
    # Define a set of unique test cookies
    test_cookies = {
        "sessionid": "abc123",
        "theme": "dark",
        "lang": "en-US",
    }

    # Perform the request with the test cookies
    response = requests.get(
        f"{BASE_URL}/cookies",
        cookies=test_cookies,
        timeout=TIMEOUT,
    )

    # Assert that the response indicates success (any 2xx code is acceptable)
    assert 200 <= response.status_code < 300, f"Unexpected status code: {response.status_code}"

    # Assert that the response claims to be JSON
    content_type = response.headers.get("Content-Type", "")
    assert "application/json" in content_type, f"Response Content-Type is not JSON: {content_type}"

    # Parse the JSON body
    try:
        json_body = response.json()
    except ValueError as e:
        pytest.fail(f"Response body is not valid JSON: {e}")

    # The exact JSON structure is not documented; we assume a mapping of cookie names to values.
    # If the service uses a different structure (e.g., a list of objects), this test will need adjustment.
    assert isinstance(json_body, dict), "JSON body is not an object/dictionary as expected."

    # Verify that each test cookie appears in the response with the correct value
    for name, value in test_cookies.items():
        assert name in json_body, f"Cookie name '{name}' missing from response JSON."
        assert json_body[name] == value, f"Cookie '{name}' value mismatch: expected '{value}', got '{json_body[name]}'"
