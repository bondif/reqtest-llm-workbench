import json
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"


def test_headers_preserve_duplicate_order():
    """
    Verify that the /headers endpoint echoes duplicate headers in the same order
    they were sent by the client.
    """
    # Define duplicate header values in a specific order
    header_name = "X-Dup-Order"
    header_values = ["first-value", "second-value", "third-value"]

    # Build the request headers preserving order.
    # The `requests` library allows duplicate headers via a list of tuples.
    request_headers = [
        (header_name, header_values[0]),
        (header_name, header_values[1]),
        (header_name, header_values[2]),
    ]

    # Send the request with a finite timeout
    response = requests.get(
        f"{BASE_URL}/headers",
        headers=request_headers,
        timeout=20,
    )

    # NOTE: The OpenAPI specification is not provided, so we cannot assert a
    # specific documented success status code. We assume the service returns
    # a successful response for a valid request.

    # Attempt to parse the response as JSON.
    # It is assumed (based on typical echo services) that the response body
    # contains a JSON object with a "headers" field mapping header names to
    # their values. Duplicate headers are expected to be represented as a list
    # preserving the original order.
    try:
        data = response.json()
    except json.JSONDecodeError:
        pytest.fail("Response is not valid JSON")

    # Retrieve the echoed headers dictionary.
    echoed_headers = data.get("headers")
    if echoed_headers is None:
        pytest.fail("Response JSON does not contain a 'headers' field")

    # Header names may be normalized (e.g., lower‑cased) by the service.
    # Perform a case‑insensitive lookup.
    echoed_key = None
    for key in echoed_headers:
        if key.lower() == header_name.lower():
            echoed_key = key
            break

    if echoed_key is None:
        pytest.fail(f"Echoed headers do not contain the expected header '{header_name}'")

    # The value associated with the header should be a list preserving order.
    echoed_values = echoed_headers[echoed_key]

    # If the service collapses duplicate headers into a single comma‑separated
    # string, the requirement is violated. We explicitly check for a list.
    if isinstance(echoed_values, str):
        pytest.fail(
            f"Duplicate header values were collapsed into a string: '{echoed_values}'. "
            "Expected a list preserving order."
        )
    if not isinstance(echoed_values, list):
        pytest.fail(
            f"Echoed header values are not a list (type={type(echoed_values)}). "
            "Expected a list preserving order."
        )

    # Assert that the order of values matches the order sent.
    assert echoed_values == header_values, (
        f"Order of duplicate header values not preserved. "
        f"Sent: {header_values}, Received: {echoed_values}"
    )
