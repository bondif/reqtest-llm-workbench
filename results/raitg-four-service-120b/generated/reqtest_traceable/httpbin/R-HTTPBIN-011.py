import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
ENDPOINT = f"{BASE_URL}/delete"
TIMEOUT = 20  # seconds


@pytest.mark.parametrize(
    "method,request_func",
    [
        ("GET", requests.get),
        ("POST", requests.post),
        ("PUT", requests.put),
        ("PATCH", requests.patch),
        ("HEAD", requests.head),
        ("OPTIONS", requests.options),
    ],
)
def test_non_delete_methods_return_405(method, request_func):
    """
    The system shall respond with HTTP 405 for methods other than DELETE on /delete.
    """
    response = request_func(ENDPOINT, timeout=TIMEOUT)
    assert response.status_code == 405, f"{method} should return 405, got {response.status_code}"


def test_delete_method_is_not_405():
    """
    DELETE on /delete should not return 405 (it should be a successful operation).
    The exact success code is not specified in the OpenAPI spec, so we only assert it is not 405.
    """
    response = requests.delete(ENDPOINT, timeout=TIMEOUT)
    assert response.status_code != 405, f"DELETE returned 405, expected a success code"
    # Note: The specific success status code (e.g., 200, 202, 204) is undocumented; we only verify it is not 405.
