import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

# NOTE: The OpenAPI specification is not provided, so the exact endpoint path and request schema are unknown.
# The following test assumes an endpoint that accepts a JSON payload containing a "squadNumber" field.
# Adjust `ENDPOINT` and request format as needed to match the actual service implementation.

ENDPOINT = "/squad"  # <-- Uncertainty: replace with the correct path if different.

@pytest.mark.parametrize(
    "invalid_squad_number",
    [
        -1,          # negative integer
        0,           # zero (not positive)
        "abc",       # non-integer string
        3.14,        # non-integer number
        None,        # null value
    ],
)
def test_squad_number_invalid_returns_422(invalid_squad_number):
    """
    The system shall respond with HTTP 422 when squadNumber is not a positive integer.
    """
    url = f"{BASE_URL}{ENDPOINT}"
    payload = {"squadNumber": invalid_squad_number}
    try:
        response = requests.post(url, json=payload, timeout=20)
    except requests.RequestException as exc:
        pytest.fail(f"Request to {url} failed: {exc}")

    assert response.status_code == 422, (
        f"Expected HTTP 422 for invalid squadNumber={invalid_squad_number!r}, "
        f"got {response.status_code} instead."
    )
