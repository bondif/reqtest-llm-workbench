import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"


def test_redirect_to_missing_url():
    """
    The requirement states that a missing 'url' query parameter must result in HTTP 400.
    """
    response = requests.get(f"{BASE_URL}/redirect-to", timeout=20)
    assert response.status_code == 400, (
        f"Expected status code 400 when 'url' parameter is missing, "
        f"got {response.status_code}"
    )


def test_redirect_to_malformed_url():
    """
    The requirement states that a malformed 'url' query parameter must result in HTTP 400.
    """
    # Using a clearly malformed URL string; the exact definition of "malformed" is not
    # specified in the OpenAPI spec, so we choose an obviously invalid URL.
    params = {"url": "ht!tp://[invalid]"}
    response = requests.get(f"{BASE_URL}/redirect-to", params=params, timeout=20)
    assert response.status_code == 400, (
        f"Expected status code 400 when 'url' parameter is malformed, "
        f"got {response.status_code}"
    )
