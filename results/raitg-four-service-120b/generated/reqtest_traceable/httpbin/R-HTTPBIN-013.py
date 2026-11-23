import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

def _is_success(status_code: int) -> bool:
    """Return True if the status code is any documented 2xx success code.
    In absence of an explicit OpenAPI spec, we treat any 2xx as success."""
    return 200 <= status_code < 300

def _get_headers(show_env: bool = False):
    """Helper to call /headers endpoint with optional show_env query param."""
    params = {"show_env": "1"} if show_env else {}
    # Include both an environment-controlled header and a regular custom header.
    custom_headers = {
        "X-Test-Env": "secret-value",
        "X-Other": "regular-value",
    }
    response = requests.get(
        f"{BASE_URL}/headers",
        params=params,
        headers=custom_headers,
        timeout=TIMEOUT,
    )
    assert _is_success(response.status_code), f"Unexpected status code: {response.status_code}"
    # The endpoint is expected to return a JSON object mapping header names to values.
    # This assumption is based on typical /headers implementations; adjust if the API differs.
    return response.json()

def test_headers_omit_env_headers_by_default():
    """
    Verify that environment-controlled internal headers (X-*-Env) are omitted
    from the /headers response when show_env=1 is not provided.
    """
    data = _get_headers(show_env=False)

    # The regular custom header should be present.
    assert "X-Other" in data, "Expected regular custom header 'X-Other' to be present"
    assert data["X-Other"] == "regular-value"

    # Environment-controlled header should be omitted.
    assert "X-Test-Env" not in data, (
        "Environment-controlled header 'X-Test-Env' should be omitted when show_env is not set"
    )

def test_headers_include_env_headers_when_requested():
    """
    Verify that environment-controlled internal headers (X-*-Env) are included
    in the /headers response when show_env=1 query parameter is set.
    """
    data = _get_headers(show_env=True)

    # Both the regular custom header and the environment-controlled header should be present.
    assert "X-Other" in data, "Expected regular custom header 'X-Other' to be present"
    assert data["X-Other"] == "regular-value"

    assert "X-Test-Env" in data, (
        "Environment-controlled header 'X-Test-Env' should be included when show_env=1"
    )
    assert data["X-Test-Env"] == "secret-value"
