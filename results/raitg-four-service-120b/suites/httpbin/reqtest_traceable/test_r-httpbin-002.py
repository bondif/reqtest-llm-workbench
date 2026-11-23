import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def _get_response(params=None):
    """Helper to perform GET /get with optional query parameters."""
    url = f"{BASE_URL}/get"
    response = requests.get(url, params=params, timeout=TIMEOUT)
    # Accept any documented successful 2xx code; in absence of spec, accept any 2xx.
    assert 200 <= response.status_code < 300, f"Unexpected status code: {response.status_code}"
    # The service is expected to return JSON; if not, this will raise.
    return response.json()


def test_get_includes_client_query_parameters():
    """
    The system shall include client-supplied query parameters under the 'args' key
    of the GET /get response body.
    """
    test_params = {"foo": "bar", "baz": "qux"}  # unique test data
    data = _get_response(params=test_params)

    # Verify that the response contains an 'args' key.
    assert "args" in data, "Response JSON does not contain 'args' key."

    # Verify that the 'args' value matches the supplied query parameters.
    # requests encodes all values as strings, so we compare stringified values.
    expected_args = {k: str(v) for k, v in test_params.items()}
    assert data["args"] == expected_args, (
        f"'args' does not match supplied query parameters. "
        f"Expected {expected_args}, got {data['args']}"
    )


def test_get_without_query_parameters_returns_empty_args():
    """
    When no query parameters are supplied, the 'args' key should be present
    and contain an empty mapping. This checks the baseline behavior.
    """
    data = _get_response(params={})

    assert "args" in data, "Response JSON does not contain 'args' key when no params are sent."
    assert data["args"] == {}, f"Expected empty 'args' dict, got {data['args']}"
