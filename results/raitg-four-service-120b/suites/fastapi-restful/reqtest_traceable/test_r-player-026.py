import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

# List of typical /players endpoints. The exact set is not documented in the provided OpenAPI spec,
# so we test a reasonable collection and gracefully handle missing endpoints.
ENDPOINTS = [
    ("GET", "/players", None),
    ("POST", "/players", {}),          # send empty JSON payload
    ("GET", "/players/1", None),
    ("PUT", "/players/1", {}),         # send empty JSON payload
    ("DELETE", "/players/1", None),
]

@pytest.mark.parametrize("method,path,payload", ENDPOINTS)
def test_players_endpoints_return_json_content_type(method, path, payload):
    url = f"{BASE_URL}{path}"
    try:
        if method == "GET":
            response = requests.get(url, timeout=TIMEOUT)
        elif method == "POST":
            response = requests.post(url, json=payload, timeout=TIMEOUT)
        elif method == "PUT":
            response = requests.put(url, json=payload, timeout=TIMEOUT)
        elif method == "DELETE":
            response = requests.delete(url, timeout=TIMEOUT)
        else:
            pytest.fail(f"Unsupported HTTP method: {method}")
    except requests.RequestException as exc:
        pytest.fail(f"Request to {url} raised an exception: {exc}")

    # The OpenAPI spec provided is empty, so we have no documented success codes.
    # We therefore treat any 2xx status as a successful response for the purpose of this requirement.
    if 200 <= response.status_code < 300:
        # Only assert when a response body is present, as the requirement applies to endpoints returning a body.
        if response.content:
            content_type = response.headers.get("Content-Type", "")
            assert content_type.startswith("application/json"), (
                f"Expected 'application/json' Content-Type for {method} {path} "
                f"but got '{content_type}' (status {response.status_code})"
            )
    else:
        # Non‑2xx responses are not required to satisfy the JSON Content‑Type requirement.
        # We simply skip the assertion for these cases.
        pytest.skip(f"{method} {path} returned non‑2xx status {response.status_code}")
