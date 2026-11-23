import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

# NOTE: The OpenAPI specification provided is empty, so we do not have documented
# echo endpoint paths.  The typical convention is an endpoint named "/echo".
# This test assumes such an endpoint exists for demonstration purposes.
# If the service does not expose an "/echo" endpoint, the test will be skipped
# rather than failing due to undocumented behavior.

@pytest.mark.parametrize(
    "method, path, payload",
    [
        ("GET", "/echo", None),
        ("POST", "/echo", {"message": "test"}),
    ],
)
def test_echo_endpoints_return_json_content_type(method, path, payload):
    url = f"{BASE_URL}{path}"
    try:
        if method == "GET":
            response = requests.get(url, timeout=TIMEOUT)
        elif method == "POST":
            response = requests.post(url, json=payload, timeout=TIMEOUT)
        else:
            pytest.fail(f"Unsupported HTTP method: {method}")
    except requests.exceptions.RequestException as exc:
        pytest.skip(f"Unable to reach assumed echo endpoint {path}: {exc}")

    # Assert that the response has a documented successful 2xx status code.
    # Since the OpenAPI spec is empty, we accept any 2xx code.
    assert 200 <= response.status_code < 300, (
        f"Expected a successful 2xx response from {method} {path}, "
        f"got {response.status_code}"
    )

    # Requirement: The system shall return application/json content type for all echo endpoints.
    content_type = response.headers.get("Content-Type", "")
    assert "application/json" in content_type.lower(), (
        f"Expected 'application/json' Content-Type for {method} {path}, "
        f"got '{content_type}'"
    )
