import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

# NOTE: The OpenAPI specification provided is empty, so the exact endpoint
# that validates a `dateOfBirth` field is not documented.  The following
# test assumes an endpoint `/parse-date` that accepts a JSON payload with a
# `dateOfBirth` property.  Adjust the path and payload as needed to match the
# actual service implementation.
ENDPOINT = "/parse-date"


@pytest.mark.parametrize(
    "payload",
    [
        # Invalid ISO‑8601 date string – should trigger a 422 response.
        {"dateOfBirth": "not-a-date"},
        # Another malformed date format.
        {"dateOfBirth": "2023/01/01"},
        # Empty string (still not a valid ISO‑8601 date).
        {"dateOfBirth": ""},
    ],
)
def test_date_of_birth_invalid_returns_422(payload):
    """
    The system shall respond with HTTP 422 when `dateOfBirth` cannot be parsed
    as an ISO‑8601 date.
    """
    url = f"{BASE_URL}{ENDPOINT}"
    try:
        response = requests.post(url, json=payload, timeout=20)
    except requests.RequestException as exc:
        pytest.fail(f"Request to {url} failed: {exc}")

    assert response.status_code == 422, (
        f"Expected HTTP 422 for payload {payload!r}, "
        f"got {response.status_code} instead."
    )
