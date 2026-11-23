import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

# Methods that the requirement states must be accepted
METHODS = [
    "GET",
    "POST",
    "PUT",
    "PATCH",
    "DELETE",
    "HEAD",
    "OPTIONS",
    "TRACE",
]

# A small set of status codes to exercise the endpoint.
# The OpenAPI spec is empty, so we assume the service echoes the code supplied in the path.
CODES = [200, 201, 400, 404, 500]


@pytest.mark.parametrize("method,code", [(m, c) for m in METHODS for c in CODES])
def test_status_endpoint_accepts_all_methods(method: str, code: int):
    """
    Verify that each HTTP method required by the specification is accepted on
    /status/<code> and that the response status code matches the code supplied
    in the URL path.
    """
    url = f"{BASE_URL}/status/{code}"

    # For methods that typically include a body, send a minimal JSON payload.
    # For others, no payload is needed.
    if method in {"POST", "PUT", "PATCH"}:
        response = requests.request(method, url, json={"sample": "data"}, timeout=20)
    else:
        response = requests.request(method, url, timeout=20)

    # The requirement does not specify response bodies; we only assert the status code.
    assert response.status_code == code, (
        f"{method} {url} returned status {response.status_code}, "
        f"expected {code}"
    )
