import uuid
import json
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def get_openapi_spec(session: requests.Session):
    """Retrieve the OpenAPI specification from the service."""
    try:
        resp = session.get(f"{BASE_URL}/openapi.json", timeout=TIMEOUT)
        resp.raise_for_status()
        return resp.json()
    except Exception:
        # If the spec cannot be retrieved, return None
        return None


def replace_path_params(path: str) -> str:
    """
    Replace all path parameters (e.g., {id}) with a placeholder value.
    """
    import re

    return re.sub(r"\{[^}]+\}", "1", path)


def is_echo_endpoint(path: str, methods: dict) -> bool:
    """
    Determine if a given path is an echo endpoint based on the presence of
    the word 'echo' in the path or any operationId containing 'echo'.
    """
    if "echo" in path.lower():
        return True
    for op in methods.values():
        if "operationId" in op and "echo" in op["operationId"].lower():
            return True
    return False


def generate_unique_test_data() -> str:
    """Generate a unique string for test data."""
    return str(uuid.uuid4())


@pytest.mark.parametrize("method,endpoint", [])
def test_echo_content_type(method, endpoint):
    """
    Test that all echo endpoints return application/json content type.
    """
    session = requests.Session()
    spec = get_openapi_spec(session)
    if not spec or "paths" not in spec:
        pytest.skip("OpenAPI specification not available or empty.")

    echo_endpoints = []
    for path, methods in spec["paths"].items():
        if is_echo_endpoint(path, methods):
            for http_method in methods:
                echo_endpoints.append((http_method.lower(), path))

    if not echo_endpoints:
        pytest.skip("No echo endpoints found in the OpenAPI specification.")

    for http_method, path in echo_endpoints:
        url = f"{BASE_URL}{replace_path_params(path)}"
        params = {"test": generate_unique_test_data()}
        json_body = {"message": generate_unique_test_data()} if http_method in {"post", "put", "patch"} else None

        # Send the request with the appropriate method
        try:
            if http_method == "get":
                resp = session.get(url, params=params, timeout=TIMEOUT)
            elif http_method == "post":
                resp = session.post(url, json=json_body, params=params, timeout=TIMEOUT)
            elif http_method == "put":
                resp = session.put(url, json=json_body, params=params, timeout=TIMEOUT)
            elif http_method == "patch":
                resp = session.patch(url, json=json_body, params=params, timeout=TIMEOUT)
            elif http_method == "delete":
                resp = session.delete(url, params=params, timeout=TIMEOUT)
            elif http_method == "head":
                resp = session.head(url, params=params, timeout=TIMEOUT)
            elif http_method == "options":
                resp = session.options(url, params=params, timeout=TIMEOUT)
            else:
                # Unsupported HTTP method; skip this endpoint
                continue
        except requests.RequestException as e:
            pytest.fail(f"Request to {url} with method {http_method.upper()} failed: {e}")

        # Assert that the response has a 2xx status code
        assert 200 <= resp.status_code < 300, (
            f"Endpoint {url} returned non-success status code {resp.status_code}"
        )

        # Assert that the Content-Type header starts with application/json
        content_type = resp.headers.get("Content-Type", "")
        assert content_type.startswith(
            "application/json"
        ), f"Endpoint {url} returned Content-Type '{content_type}', expected 'application/json'"

        # Note: If the service uses a different content type for echo endpoints,
        # this test will fail. Adjust the assertion accordingly if the specification
        # changes.
