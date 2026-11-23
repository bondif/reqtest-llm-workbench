import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
# NOTE: The OpenAPI specification provided is empty, so the exact path of the echo endpoint is not documented.
# We assume a conventional '/echo' endpoint exists that returns a JSON object containing an 'origin' field.
ECHO_ENDPOINT = "/echo"
TIMEOUT = 20  # seconds


def _is_success_status(code: int) -> bool:
    """Return True if the HTTP status code is a documented successful 2xx code.
    Since the spec is empty, we accept any 2xx status as success."""
    return 200 <= code < 300


def test_origin_from_x_forwarded_for():
    """When X-Forwarded-For header is present, the response 'origin' field must match its value."""
    test_ip = "1.2.3.4"
    headers = {"X-Forwarded-For": test_ip}
    url = f"{BASE_URL}{ECHO_ENDPOINT}"
    response = requests.get(url, headers=headers, timeout=TIMEOUT)

    assert _is_success_status(response.status_code), f"Unexpected status code: {response.status_code}"
    json_body = response.json()
    assert "origin" in json_body, "Response JSON does not contain 'origin' field"
    assert json_body["origin"] == test_ip, (
        f"Origin field should reflect X-Forwarded-For header value '{test_ip}', got '{json_body['origin']}'"
    )


def test_origin_from_remote_addr_when_no_x_forwarded_for():
    """When X-Forwarded-For header is absent, the response 'origin' field must reflect the remote address."""
    # The client connects from localhost in the test environment, so we expect '127.0.0.1'.
    expected_ip = "127.0.0.1"
    url = f"{BASE_URL}{ECHO_ENDPOINT}"
    response = requests.get(url, timeout=TIMEOUT)

    assert _is_success_status(response.status_code), f"Unexpected status code: {response.status_code}"
    json_body = response.json()
    assert "origin" in json_body, "Response JSON does not contain 'origin' field"
    assert json_body["origin"] == expected_ip, (
        f"Origin field should reflect remote address '{expected_ip}' when X-Forwarded-For is absent, "
        f"got '{json_body['origin']}'"
    )
