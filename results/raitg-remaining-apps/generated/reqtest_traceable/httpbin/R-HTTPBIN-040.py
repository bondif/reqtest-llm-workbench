import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_duplicate_header_order_preserved():
    """
    The system shall preserve the client-supplied order of duplicate headers in the /headers echo response.
    """
    # Unique test data for duplicate headers
    duplicate_headers = [
        ("X-Test", "first"),
        ("X-Test", "second"),
        ("X-Test", "third"),
    ]

    # Send request with duplicate headers preserving order
    response = requests.get(
        f"{BASE_URL}/headers",
        headers=duplicate_headers,
        timeout=20,
    )

    # Assert that the request succeeded (any 2xx status code is acceptable)
    assert response.ok, f"Unexpected status code: {response.status_code}"

    # Parse the JSON response
    try:
        data = response.json()
    except ValueError:
        pytest.fail("Response is not valid JSON")

    # The echo service may return headers under a 'headers' key or directly as the root object.
    # We handle both possibilities.
    headers_dict = data.get("headers", data)

    # Header names are case-insensitive; find the key that matches 'X-Test'
    header_key = next(
        (k for k in headers_dict if k.lower() == "x-test"),
        None,
    )
    assert header_key is not None, "Response does not contain the 'X-Test' header"

    header_value = headers_dict[header_key]

    # The service may return the header values as a list or as a comma-separated string.
    # We support both formats to accommodate typical echo implementations.
    expected_values = ["first", "second", "third"]

    if isinstance(header_value, list):
        # Direct list of values
        assert header_value == expected_values, (
            f"Header values order mismatch. Expected {expected_values}, got {header_value}"
        )
    elif isinstance(header_value, str):
        # Comma-separated string; split and strip whitespace
        actual_values = [v.strip() for v in header_value.split(",")]
        assert actual_values == expected_values, (
            f"Header values order mismatch. Expected {expected_values}, got {actual_values}"
        )
    else:
        # Unexpected format; fail the test to highlight the defect
        pytest.fail(
            f"Unexpected header value type: {type(header_value).__name__}. "
            f"Expected list or string containing the values in order."
        )
