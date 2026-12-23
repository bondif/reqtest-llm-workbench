import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

@pytest.mark.parametrize(
    "method",
    [
        "POST",
        "PUT",
        "DELETE",
        "PATCH",
        "HEAD",
    ],
)
def test_non_get_methods_return_405(method: str) -> None:
    """
    Verify that any non-GET request to /get returns HTTP 405 Method Not Allowed.
    """
    url = f"{BASE_URL}/get"

    # For HEAD requests, no body is sent; for others, send a simple JSON payload.
    if method == "HEAD":
        response = requests.request(method, url, timeout=20)
    else:
        response = requests.request(method, url, json={"sample": "data"}, timeout=20)

    assert (
        response.status_code == 405
    ), f"{method} request to /get should return 405, got {response.status_code}"
